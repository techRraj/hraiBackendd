const tones: Record<string, string> = {
  gray: "bg-ink-100 text-ink-700",
  green: "bg-emerald-50 text-emerald-700",
  yellow: "bg-amber-50 text-amber-700",
  red: "bg-red-50 text-red-700",
  blue: "bg-brand-50 text-brand-700",
};

export function Badge({
  children,
  tone = "gray",
}: {
  children: React.ReactNode;
  tone?: keyof typeof tones;
}) {
  return <span className={`badge ${tones[tone]}`}>{children}</span>;
}