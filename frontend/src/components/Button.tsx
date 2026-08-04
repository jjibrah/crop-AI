import type { MouseEventHandler, ReactNode } from 'react'

type ButtonProps = {
  children: ReactNode
  secondary?: boolean
  onClick?: MouseEventHandler<HTMLButtonElement>
  type?: 'button' | 'submit'
  disabled?: boolean
  className?: string
}

export function Button({
  children,
  secondary = false,
  onClick,
  type = 'button',
  disabled = false,
  className = '',
}: ButtonProps) {
  const baseClass = secondary ? 'button secondary' : 'button'
  const combinedClass = `${baseClass} ${className}`.trim()

  return (
    <button type={type} onClick={onClick} disabled={disabled} className={combinedClass}>
      {children}
    </button>
  )
}

