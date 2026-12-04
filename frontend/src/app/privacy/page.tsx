export default function PrivacyPage() {
  return (
    <div className="mx-auto max-w-3xl">
      <h1 className="text-2xl font-bold">Privacy and disclaimer</h1>

      <section className="mt-6">
        <h2 className="text-lg font-semibold">What this app is</h2>
        <p className="mt-1 text-sm">
          Citizen Benefit Navigator helps you discover Indian government schemes
          and see which of their recorded criteria your profile appears to meet.
          It is informational only. It is not an official government eligibility
          decision, and it does not submit applications to any government
          department. Always confirm details on the official scheme website.
        </p>
      </section>

      <section className="mt-6">
        <h2 className="text-lg font-semibold">About our scheme data</h2>
        <p className="mt-1 text-sm">
          Each scheme shows a verification status. Records marked &quot;Not yet
          verified&quot; have not been checked against the official source in
          this project, so they can never show &quot;appears eligible&quot;.
          Scheme rules change, so confirm every condition on the official
          website.
        </p>
      </section>

      <section className="mt-6">
        <h2 className="text-lg font-semibold">Your profile information</h2>
        <ul className="mt-1 list-disc pl-5 text-sm">
          <li>Every profile field is optional. Share only what you are comfortable with.</li>
          <li>We use it only to compare against scheme criteria and rank results.</li>
          <li>A blank field means &quot;not provided&quot;. It is never treated as &quot;no&quot; and never makes you ineligible.</li>
          <li>Sensitive fields (social category, disability) are only needed if a scheme asks for them.</li>
          <li>You can edit or delete your profile at any time from the Profile page.</li>
          <li>Your password is stored only as a secure hash, never as plain text.</li>
        </ul>
      </section>

      <section className="mt-6">
        <h2 className="text-lg font-semibold">How the results are produced</h2>
        <ul className="mt-1 list-disc pl-5 text-sm">
          <li>Eligibility results come from fixed, testable rules, not from AI.</li>
          <li>Search and the AI Agent use a small AI model that measures closeness of meaning. Those scores are not a chance of being eligible.</li>
          <li>The AI Agent answers only from stored scheme records and says so when nothing matches.</li>
        </ul>
      </section>

      <section className="mt-6">
        <h2 className="text-lg font-semibold">Project limitations</h2>
        <p className="mt-1 text-sm">
          This is a college project with a small set of central schemes, all
          currently unverified. It is not a substitute for official advice.
        </p>
      </section>
    </div>
  );
}
