import { Loader2 } from "lucide-react";

interface SpinnerProps {
  size?: number | "sm" | "md" | "lg";
  className?: string;
}

export function Spinner({ size = "md", className }: SpinnerProps) {
  const sizeClass = typeof size === "number" ? size : 
    size === "sm" ? 16 : size === "lg" ? 32 : 24;

  return <Loader2 size={sizeClass} className={`animate-spin ${className}`} />;
}