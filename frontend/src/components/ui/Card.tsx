import { cn } from "@/lib/cn";
import { HTMLAttributes } from "react";

export function Card({
  className,
  children,
  ...props
}: HTMLAttributes<HTMLDivElement>) {
  return (
    <div
      className={cn(
        "bg-white rounded-md border border-gray-200 p-6",
        className,
      )}
      {...props}
    >
      {children}
    </div>
  );
}
