import { LucideIcon } from 'lucide-react';

interface MetricCardProps {
  title: string;
  value: string;
  color: 'green' | 'red' | 'blue' | 'purple' | 'orange';
  icon?: LucideIcon;
  trend?: {
    value: number;
    isPositive: boolean;
  };
}

const colorClasses = {
  green: {
    bg: 'bg-green-50',
    border: 'border-green-200',
    text: 'text-green-700',
    iconBg: 'bg-green-100',
    iconColor: 'text-green-600',
  },
  red: {
    bg: 'bg-red-50',
    border: 'border-red-200',
    text: 'text-red-700',
    iconBg: 'bg-red-100',
    iconColor: 'text-red-600',
  },
  blue: {
    bg: 'bg-blue-50',
    border: 'border-blue-200',
    text: 'text-blue-700',
    iconBg: 'bg-blue-100',
    iconColor: 'text-blue-600',
  },
  purple: {
    bg: 'bg-purple-50',
    border: 'border-purple-200',
    text: 'text-purple-700',
    iconBg: 'bg-purple-100',
    iconColor: 'text-purple-600',
  },
  orange: {
    bg: 'bg-orange-50',
    border: 'border-orange-200',
    text: 'text-orange-700',
    iconBg: 'bg-orange-100',
    iconColor: 'text-orange-600',
  },
};

export default function MetricCard({ title, value, color, icon: Icon, trend }: MetricCardProps) {
  const colors = colorClasses[color];

  return (
    <div
      className={`${colors.bg} ${colors.border} border-2 rounded-xl p-6 shadow-sm hover:shadow-md transition-shadow duration-200`}
    >
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <p className={`text-sm font-medium ${colors.text} mb-1 opacity-80`}>{title}</p>
          <p className={`text-3xl font-bold ${colors.text} mb-2`}>{value}</p>
          {trend && (
            <div className="flex items-center space-x-1">
              <span className={`text-xs font-medium ${trend.isPositive ? 'text-green-600' : 'text-red-600'}`}>
                {trend.isPositive ? '↑' : '↓'} {Math.abs(trend.value)}%
              </span>
              <span className="text-xs text-gray-500">vs last period</span>
            </div>
          )}
        </div>
        {Icon && (
          <div className={`${colors.iconBg} rounded-lg p-3`}>
            <Icon className={`h-6 w-6 ${colors.iconColor}`} />
          </div>
        )}
      </div>
    </div>
  );
}
