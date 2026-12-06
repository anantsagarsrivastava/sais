import React from 'react';
import { cn } from '@/utils/cn';

interface LogoProps {
  className?: string;
  showSubtext?: boolean;
}

/**
 * Minimalist SAIS brand mark — understated monochrome geometry with a subtle botanical accent.
 */
export const Logo: React.FC<LogoProps> = ({ className, showSubtext = false }) => {
  return (
    <div className={cn('flex items-center gap-3 select-none', className)}>
      <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-zinc-900 border border-white/15 shadow-subtle">
        <svg
          viewBox="0 0 28 28"
          fill="none"
          xmlns="http://www.w3.org/2000/svg"
          className="h-5 w-5"
          aria-hidden="true"
        >
          <path
            d="M22 6C13.5 6 7 10.6 6.5 19.8C6.5 20.6 7.1 21.2 7.9 21.2C17.1 21.2 22 14.9 22 6Z"
            stroke="#FAFAFA"
            strokeWidth="1.75"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
          <path
            d="M7.5 20.5C11.2 16.8 14.8 13.4 19 9.5"
            stroke="#34D399"
            strokeWidth="1.6"
            strokeLinecap="round"
          />
        </svg>
      </div>
      <div className="flex flex-col leading-none">
        <span className="font-display text-base font-bold tracking-tight text-zinc-50">
          SAIS
        </span>
        {showSubtext && (
          <span className="text-[10px] font-medium uppercase tracking-[0.18em] text-zinc-400 mt-0.5">
            Agri Intelligence
          </span>
        )}
      </div>
    </div>
  );
};
