// The agent's face: a saffron-to-green badge with a sparkle. It pulses while
// the agent is working (and stays still for visitors who prefer less motion).
export default function AgentAvatar({
  busy = false,
  size = "md",
}: {
  busy?: boolean;
  size?: "sm" | "md" | "lg";
}) {
  const dims =
    size === "lg" ? "h-14 w-14" : size === "sm" ? "h-8 w-8" : "h-10 w-10";
  const icon = size === "lg" ? "h-8 w-8" : size === "sm" ? "h-4 w-4" : "h-5 w-5";
  return (
    <span
      className={`relative inline-flex ${dims} shrink-0 items-center justify-center rounded-full bg-gradient-to-br from-orange-500 to-green-600 text-white shadow-md`}
    >
      {busy && (
        <span
          className="absolute inset-0 rounded-full bg-orange-400/50 motion-safe:animate-ping"
          aria-hidden="true"
        />
      )}
      <svg
        viewBox="0 0 24 24"
        fill="currentColor"
        className={`relative ${icon}`}
        aria-hidden="true"
      >
        <path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8L12 3z" />
        <path d="M19 15l.7 2 2 .7-2 .7-.7 2-.7-2-2-.7 2-.7.7-2z" />
      </svg>
    </span>
  );
}
