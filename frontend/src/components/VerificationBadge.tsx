export default function VerificationBadge({ status }: { status: string }) {
  const styles: Record<string, string> = {
    verified: "bg-green-100 text-green-800 border-green-300",
    unverified: "bg-amber-100 text-amber-900 border-amber-300",
    sample: "bg-gray-100 text-gray-700 border-gray-300",
  };
  const labels: Record<string, string> = {
    verified: "Verified",
    unverified: "Not yet verified",
    sample: "Sample data",
  };
  return (
    <span
      className={`inline-block rounded border px-2 py-0.5 text-xs font-medium ${
        styles[status] ?? styles.sample
      }`}
    >
      {labels[status] ?? status}
    </span>
  );
}
