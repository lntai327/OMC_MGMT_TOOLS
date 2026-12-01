import React, { useCallback, useEffect, useLayoutEffect, useRef } from 'react';

interface TextareaProps extends React.TextareaHTMLAttributes<HTMLTextAreaElement> {
  label?: string;
  error?: string;
  helperText?: string;
  minRows?: number;
  maxRows?: number;
}

/**
 * Auto-resizing textarea matching Input styling, bounded between minRows and maxRows.
 */
export const Textarea: React.FC<TextareaProps> = ({
  label,
  error,
  helperText,
  minRows = 1,
  maxRows = 4,
  className = '',
  id,
  value,
  onChange,
  ...props
}) => {
  const textareaId = id || props.name;
  const textareaRef = useRef<HTMLTextAreaElement | null>(null);

  const adjustHeight = useCallback(() => {
    const el = textareaRef.current;
    if (!el) return;

    el.style.height = 'auto';

    const style = window.getComputedStyle(el);
    const lineHeight = parseFloat(style.lineHeight) || 24;
    const paddingTop = parseFloat(style.paddingTop) || 0;
    const paddingBottom = parseFloat(style.paddingBottom) || 0;
    const borderTop = parseFloat(style.borderTopWidth) || 0;
    const borderBottom = parseFloat(style.borderBottomWidth) || 0;

    const extraHeight = paddingTop + paddingBottom + borderTop + borderBottom;
    const minHeight = minRows * lineHeight + extraHeight;
    const maxHeight = maxRows * lineHeight + extraHeight;
    const contentHeight = el.scrollHeight + borderTop + borderBottom;
    const nextHeight = Math.min(Math.max(contentHeight, minHeight), maxHeight);

    el.style.height = `${nextHeight}px`;
    el.style.overflowY = contentHeight > maxHeight ? 'auto' : 'hidden';
  }, [minRows, maxRows]);

  useLayoutEffect(() => {
    adjustHeight();
  }, [adjustHeight, value]);

  useEffect(() => {
    window.addEventListener('resize', adjustHeight);
    return () => window.removeEventListener('resize', adjustHeight);
  }, [adjustHeight]);

  const handleChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    onChange?.(e);
    adjustHeight();
  };

  return (
    <div className="w-full">
      {label && (
        <label htmlFor={textareaId} className="block text-sm font-bold text-slate-800 mb-1.5 tracking-tight">
          {label}
        </label>
      )}
      <div className="relative flex items-center">
        <textarea
          ref={textareaRef}
          id={textareaId}
          rows={minRows}
          value={value}
          onChange={handleChange}
          className={`w-full px-3.5 py-2.5 bg-white border-2 rounded-lg text-base text-slate-900 transition-[border-color,box-shadow] focus:outline-none focus:ring-2 focus:ring-brand-400 focus:border-brand-600 placeholder-slate-400 shadow-sm resize-none ${error ? 'border-rose-400 focus:ring-rose-400 focus:border-rose-600 bg-rose-50/20' : 'border-slate-300 hover:border-slate-400'
            } ${className}`}
          {...props}
        />
      </div>
      {error && <p className="mt-1 text-sm font-medium text-rose-600">{error}</p>}
      {helperText && !error && <p className="mt-1 text-sm text-slate-500">{helperText}</p>}
    </div>
  );
};
