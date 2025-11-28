"""File parsing service for CSV, PDF, and Excel files with edge case handling."""
import chardet
import pandas as pd
from pathlib import Path
from typing import Any, Optional
from io import BytesIO
import pdfplumber
import openpyxl

from app.utils.security import sanitize_csv_cell
from app.utils.logger import logger


class FileParser:
    """Parse various file formats into transaction data."""
    
    @staticmethod
    def detect_encoding(file_content: bytes) -> str:
        """Detect file encoding.
        
        Args:
            file_content: File content as bytes
            
        Returns:
            Detected encoding name
        """
        try:
            result = chardet.detect(file_content)
            encoding = result.get("encoding", "utf-8")
            
            # Fallback to common encodings if detection fails
            if not encoding or encoding.lower() == "ascii":
                # Try UTF-8 first
                try:
                    file_content.decode("utf-8")
                    return "utf-8"
                except UnicodeDecodeError:
                    pass
                
                # Try Latin-1
                try:
                    file_content.decode("latin-1")
                    return "latin-1"
                except UnicodeDecodeError:
                    pass
                
                return "utf-8"  # Default fallback
            
            return encoding
        except Exception as e:
            logger.warning(f"Encoding detection failed: {e}, using utf-8")
            return "utf-8"
    
    @staticmethod
    def normalize_headers(headers: list[str]) -> dict[str, str]:
        """Normalize column headers to standard names.
        
        Args:
            headers: List of header names
            
        Returns:
            Dictionary mapping original headers to normalized names
        """
        mapping = {}
        
        # Standard mappings
        header_mappings = {
            "date": ["date", "transaction_date", "transaction date", "fecha"],
            "item_name": ["item_name", "item name", "item", "product", "product_name", "producto"],
            "category": ["category", "cat", "categoria"],
            "quantity": ["quantity", "qty", "qty.", "cantidad"],
            "unit_price": ["unit_price", "unit price", "price", "selling_price", "selling price", "precio"],
            "cost_price": ["cost_price", "cost price", "cost", "purchase_price", "purchase price", "costo"],
            "supplier": ["supplier", "vendor", "proveedor"],
            "currency": ["currency", "curr", "moneda"],
        }
        
        for normalized_name, possible_names in header_mappings.items():
            for header in headers:
                header_lower = header.lower().strip().replace("_", " ").replace("-", " ")
                for possible in possible_names:
                    if header_lower == possible.lower():
                        mapping[header] = normalized_name
                        break
        
        return mapping
    
    @staticmethod
    def parse_csv(
        file_path: Path,
        encoding: Optional[str] = None,
        chunk_size: Optional[int] = None
    ) -> list[dict[str, Any]]:
        """Parse CSV file into list of dictionaries.
        
        Args:
            file_path: Path to CSV file
            encoding: Optional encoding (auto-detected if not provided)
            chunk_size: Optional chunk size for large files
            
        Returns:
            List of row dictionaries
        """
        rows = []
        
        try:
            # Read file content for encoding detection
            if encoding is None:
                with open(file_path, "rb") as f:
                    content = f.read()
                    encoding = FileParser.detect_encoding(content)
            
            # Parse CSV
            if chunk_size:
                # Stream large files in chunks
                for chunk in pd.read_csv(
                    file_path,
                    encoding=encoding,
                    chunksize=chunk_size,
                    on_bad_lines="skip",
                    dtype=str  # Keep everything as string for later processing
                ):
                    rows.extend(FileParser._process_dataframe_chunk(chunk))
            else:
                df = pd.read_csv(
                    file_path,
                    encoding=encoding,
                    on_bad_lines="skip",
                    dtype=str
                )
                rows = FileParser._process_dataframe_chunk(df)
            
            return rows
            
        except Exception as e:
            logger.error(f"Error parsing CSV file {file_path}: {e}")
            raise ValueError(f"Failed to parse CSV file: {str(e)}") from e
    
    @staticmethod
    def _process_dataframe_chunk(df: pd.DataFrame) -> list[dict[str, Any]]:
        """Process a DataFrame chunk into row dictionaries.
        
        Args:
            df: DataFrame to process
            
        Returns:
            List of row dictionaries with normalized headers
        """
        if df.empty:
            return []
        
        # Normalize headers
        header_mapping = FileParser.normalize_headers(df.columns.tolist())
        
        rows = []
        for _, row in df.iterrows():
            row_dict = {}
            for col in df.columns:
                normalized_col = header_mapping.get(col, col.lower().replace(" ", "_"))
                value = row[col]
                
                # Handle NaN and None values
                if pd.isna(value):
                    value = ""
                
                # Sanitize CSV cell
                value = sanitize_csv_cell(value)
                row_dict[normalized_col] = value
            
            rows.append(row_dict)
        
        return rows
    
    @staticmethod
    def parse_excel(
        file_path: Path,
        sheet_name: Optional[str] = None
    ) -> list[dict[str, Any]]:
        """Parse Excel file into list of dictionaries.
        
        Args:
            file_path: Path to Excel file
            sheet_name: Optional sheet name (processes first sheet if not provided)
            
        Returns:
            List of row dictionaries
        """
        try:
            # Read Excel file
            if sheet_name:
                df = pd.read_excel(file_path, sheet_name=sheet_name, dtype=str)
            else:
                # Read first sheet
                excel_file = pd.ExcelFile(file_path)
                df = pd.read_excel(excel_file, sheet_name=excel_file.sheet_names[0], dtype=str)
            
            return FileParser._process_dataframe_chunk(df)
            
        except Exception as e:
            logger.error(f"Error parsing Excel file {file_path}: {e}")
            raise ValueError(f"Failed to parse Excel file: {str(e)}") from e
    
    @staticmethod
    def parse_pdf(file_path: Path) -> list[dict[str, Any]]:
        """Parse PDF file and extract tabular data.
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            List of row dictionaries
            
        Note:
            PDF parsing is more complex and may require OCR for scanned documents.
            This implementation handles text-based PDFs with tables.
        """
        rows = []
        
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    # Extract tables from page
                    tables = page.extract_tables()
                    
                    if not tables:
                        continue
                    
                    # Process first table (assuming single table per page)
                    for table in tables:
                        if not table:
                            continue
                        
                        # Assume first row is header
                        if len(table) < 2:
                            continue
                        
                        headers = [str(cell).strip() if cell else "" for cell in table[0]]
                        
                        # Normalize headers
                        header_mapping = FileParser.normalize_headers(headers)
                        
                        # Process data rows
                        for row_data in table[1:]:
                            if not row_data or all(not cell for cell in row_data):
                                continue
                            
                            row_dict = {}
                            for i, cell in enumerate(row_data):
                                if i >= len(headers):
                                    break
                                
                                header = headers[i]
                                normalized_col = header_mapping.get(header, header.lower().replace(" ", "_"))
                                
                                # Clean cell value
                                value = str(cell).strip() if cell else ""
                                value = sanitize_csv_cell(value)
                                row_dict[normalized_col] = value
                            
                            if row_dict:
                                rows.append(row_dict)
            
            return rows
            
        except Exception as e:
            logger.error(f"Error parsing PDF file {file_path}: {e}")
            raise ValueError(f"Failed to parse PDF file: {str(e)}") from e
    
    @staticmethod
    def parse_file(file_path: Path, file_type: Optional[str] = None) -> list[dict[str, Any]]:
        """Parse file based on extension or provided type.
        
        Args:
            file_path: Path to file
            file_type: Optional file type override
            
        Returns:
            List of row dictionaries
        """
        if file_type is None:
            file_type = file_path.suffix.lower()
        
        if file_type == ".csv":
            return FileParser.parse_csv(file_path)
        elif file_type in [".xlsx", ".xls"]:
            return FileParser.parse_excel(file_path)
        elif file_type == ".pdf":
            return FileParser.parse_pdf(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")
