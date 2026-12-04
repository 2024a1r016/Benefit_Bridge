import Illustration from "@/components/Illustration";
import IllustrationMore from "@/components/IllustrationMore";

// Picks the right illustration for a scheme's category.
export default function SchemeArt({
  category,
  className = "",
}: {
  category: string;
  className?: string;
}) {
  switch (category) {
    case "agriculture":
      return <Illustration name="farmer" className={className} />;
    case "women_child":
      return <Illustration name="family" className={className} />;
    case "senior_citizens":
      return <Illustration name="senior" className={className} />;
    case "education":
      return <Illustration name="student" className={className} />;
    case "entrepreneurship":
      return <Illustration name="entrepreneur" className={className} />;
    case "financial":
      return <IllustrationMore name="finance" className={className} />;
    case "housing":
      return <IllustrationMore name="housing" className={className} />;
    case "healthcare":
      return <IllustrationMore name="health" className={className} />;
    default:
      return <Illustration name="work" className={className} />;
  }
}
