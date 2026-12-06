import React from 'react';
import { motion, type HTMLMotionProps } from 'framer-motion';
import { cn } from '@/utils/cn';

interface GlassCardProps extends HTMLMotionProps<'div'> {
  hoverable?: boolean;
  children: React.ReactNode;
}

export const GlassCard: React.FC<GlassCardProps> = ({
  hoverable = false,
  className,
  children,
  ...props
}) => {
  return (
    <motion.div
      className={cn(
        'rounded-2xl p-6',
        hoverable ? 'glass-card-hover' : 'glass-card',
        className
      )}
      {...props}
    >
      {children}
    </motion.div>
  );
};
