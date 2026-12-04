// Questions, voice matching and request building for the /guide questionnaire.
// A skipped question is simply absent from the answers, so the backend treats it as unknown.

export type Lang = "en" | "hi" | "ur";
export type Text3 = Record<Lang, string>;
export type QuestionId = "age" | "state" | "work" | "income" | "disability" | "gender";
export type Answers = Partial<Record<QuestionId, string | number>>;

// The Hindi and Urdu wording below was written by the developer and has NOT been
// checked by a native speaker. The page shows a notice while this is true.
export const NEEDS_NATIVE_CHECK = true;

export const SKIP = "__skip";

export function langFromVoiceCode(code: string): Lang {
  if (code.startsWith("hi")) return "hi";
  if (code.startsWith("ur")) return "ur";
  return "en";
}

export const UI = {
  title: { en: "Find schemes for me", hi: "मेरे लिए योजनाएँ खोजें", ur: "میرے لیے اسکیمیں تلاش کریں" },
  skip: { en: "Skip / not sure", hi: "छोड़ें / पता नहीं", ur: "چھوڑیں / معلوم نہیں" },
  back: { en: "Back", hi: "पीछे", ur: "پیچھے" },
  next: { en: "Next", hi: "आगे", ur: "آگے" },
  show: { en: "Show my schemes", hi: "मेरी योजनाएँ दिखाएँ", ur: "میری اسکیمیں دکھائیں" },
  notHeard: {
    en: "I could not match that. Please tap an answer.",
    hi: "मैं समझ नहीं पाया। कृपया एक उत्तर दबाएँ।",
    ur: "میں سمجھ نہیں سکا۔ براہ کرم ایک جواب دبائیں۔",
  },
} satisfies Record<string, Text3>;

export type GuideOption = { value: string; label: Text3; icon: string; say: string[] };
export type GuideQuestion = {
  id: QuestionId;
  kind: "age" | "state" | "choice";
  prompt: Text3;
  options: GuideOption[];
};

const YES: GuideOption = {
  value: "yes", icon: "✅",
  label: { en: "Yes", hi: "हाँ", ur: "جی ہاں" },
  say: ["yes", "yeah", "yep", "haan", "हाँ", "हां", "जी हाँ", "جی ہاں", "ہاں"],
};
const NO: GuideOption = {
  value: "no", icon: "❌",
  label: { en: "No", hi: "नहीं", ur: "نہیں" },
  say: ["no", "nope", "nahi", "nahin", "नहीं", "نہیں"],
};

export const QUESTIONS: GuideQuestion[] = [
  {
    id: "age", kind: "age", options: [],
    prompt: { en: "How old are you?", hi: "आपकी उम्र कितनी है?", ur: "آپ کی عمر کتنی ہے؟" },
  },
  {
    id: "state", kind: "state", options: [],
    prompt: {
      en: "Which state or Union Territory do you live in?",
      hi: "आप किस राज्य या केंद्र शासित प्रदेश में रहते हैं?",
      ur: "آپ کس ریاست یا مرکز کے زیرِ انتظام علاقے میں رہتے ہیں؟",
    },
  },
  {
    id: "work", kind: "choice",
    prompt: { en: "What work do you do?", hi: "आप क्या काम करते हैं?", ur: "آپ کیا کام کرتے ہیں؟" },
    options: [
      { value: "farmer", icon: "🌾", label: { en: "Farmer", hi: "किसान", ur: "کسان" },
        say: ["farmer", "farming", "kisan", "किसान", "کسان"] },
      { value: "student", icon: "📚", label: { en: "Student", hi: "विद्यार्थी", ur: "طالب علم" },
        say: ["student", "विद्यार्थी", "छात्र", "طالب"] },
      { value: "daily_wage_worker", icon: "🧱", label: { en: "Worker / daily wage", hi: "मज़दूर", ur: "مزدور" },
        say: ["worker", "labour", "labor", "wage", "मज़दूर", "मजदूर", "مزدور"] },
      { value: "unemployed", icon: "🔎", label: { en: "Looking for work", hi: "काम की तलाश में", ur: "کام کی تلاش میں" },
        say: ["unemployed", "looking for work", "job", "बेरोज़गार", "बेरोजगार", "काम की तलाश", "بے روزگار"] },
      { value: "retired", icon: "🧓", label: { en: "Senior / retired", hi: "बुज़ुर्ग / सेवानिवृत्त", ur: "بزرگ / ریٹائرڈ" },
        say: ["senior", "retired", "old", "बुज़ुर्ग", "बुजुर्ग", "सेवानिवृत्त", "بزرگ", "ریٹائر"] },
      { value: "homemaker", icon: "🏠", label: { en: "Homemaker", hi: "गृहिणी", ur: "گھریلو خاتون" },
        say: ["homemaker", "housewife", "गृहिणी", "गृहणी", "گھریلو"] },
    ],
  },
  {
    id: "income", kind: "choice",
    prompt: {
      en: "About how much does your family earn in a year?",
      hi: "आपके परिवार की सालाना कमाई लगभग कितनी है?",
      ur: "آپ کے خاندان کی سالانہ آمدنی تقریباً کتنی ہے؟",
    },
    options: [
      { value: "below_1_lakh", icon: "₹", label: { en: "Less than ₹1 lakh", hi: "₹1 लाख से कम", ur: "₹1 لاکھ سے کم" },
        say: ["below 1", "less than 1", "under 1", "1 लाख से कम", "1 لاکھ سے کم"] },
      { value: "1_to_2_5_lakh", icon: "₹₹", label: { en: "₹1 to 2.5 lakh", hi: "₹1 से 2.5 लाख", ur: "₹1 سے 2.5 لاکھ" },
        say: ["1 to 2", "one to two", "1 से 2", "1 سے 2"] },
      { value: "2_5_to_5_lakh", icon: "₹₹₹", label: { en: "₹2.5 to 5 lakh", hi: "₹2.5 से 5 लाख", ur: "₹2.5 سے 5 لاکھ" },
        say: ["2.5 to 5", "2 to 5", "2.5 से 5", "2.5 سے 5"] },
      { value: "5_to_8_lakh", icon: "₹₹₹₹", label: { en: "₹5 to 8 lakh", hi: "₹5 से 8 लाख", ur: "₹5 سے 8 لاکھ" },
        say: ["5 to 8", "five to eight", "5 से 8", "5 سے 8"] },
      { value: "above_8_lakh", icon: "₹₹₹₹₹", label: { en: "More than ₹8 lakh", hi: "₹8 लाख से ज़्यादा", ur: "₹8 لاکھ سے زیادہ" },
        say: ["above 8", "more than 8", "over 8", "8 से ज़्यादा", "8 से ज्यादा", "8 سے زیادہ"] },
    ],
  },
  {
    id: "disability", kind: "choice",
    prompt: { en: "Do you have a disability?", hi: "क्या आपको कोई विकलांगता है?", ur: "کیا آپ کو کوئی معذوری ہے؟" },
    options: [YES, NO],
  },
  {
    id: "gender", kind: "choice",
    prompt: {
      en: "Are you a woman, a man, or other?",
      hi: "आप महिला हैं, पुरुष हैं या अन्य?",
      ur: "آپ خاتون ہیں، مرد ہیں یا دیگر؟",
    },
    options: [
      { value: "female", icon: "👩", label: { en: "Woman", hi: "महिला", ur: "خاتون" },
        say: ["woman", "female", "lady", "girl", "महिला", "औरत", "خاتون", "عورت"] },
      { value: "male", icon: "👨", label: { en: "Man", hi: "पुरुष", ur: "مرد" },
        say: ["man", "male", "boy", "पुरुष", "आदमी", "مرد"] },
      { value: "other", icon: "🧑", label: { en: "Other", hi: "अन्य", ur: "دیگر" },
        say: ["other", "अन्य", "دیگر"] },
    ],
  },
];

// The names must match the spelling used in the schemes' applicable_states.
export const INDIA_STATES = [
  "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa",
  "Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka", "Kerala",
  "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram", "Nagaland",
  "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura",
  "Uttar Pradesh", "Uttarakhand", "West Bengal",
  "Andaman and Nicobar Islands", "Chandigarh",
  "Dadra and Nagar Haveli and Daman and Diu", "Delhi", "Jammu and Kashmir",
  "Ladakh", "Lakshadweep", "Puducherry",
];

// Only a few Hindi and Urdu spellings are handled by voice; other states can be picked from the list.
const STATE_ALIASES: Record<string, string> = {
  kashmir: "Jammu and Kashmir", jammu: "Jammu and Kashmir",
  "जम्मू": "Jammu and Kashmir", "कश्मीर": "Jammu and Kashmir",
  "جموں": "Jammu and Kashmir", "کشمیر": "Jammu and Kashmir",
  "दिल्ली": "Delhi", "دہلی": "Delhi",
};

function toAsciiDigits(s: string): string {
  return s
    .replace(/[\u0966-\u096F]/g, (d) => String(d.charCodeAt(0) - 0x0966))
    .replace(/[\u06F0-\u06F9]/g, (d) => String(d.charCodeAt(0) - 0x06f0))
    .replace(/[\u0660-\u0669]/g, (d) => String(d.charCodeAt(0) - 0x0660));
}

function tokenize(text: string): string[] {
  return text.split(/[\s,.;:!?\u0964\u061F\u060C]+/).filter(Boolean);
}

// Short keywords must be a whole word; longer ones may appear inside the sentence.
function kwMatch(kw: string, text: string, tokens: string[]): boolean {
  return tokens.includes(kw) || (kw.length >= 4 && text.includes(kw));
}

const SKIP_WORDS = [
  "skip", "not sure", "don't know", "dont know", "pata nahi",
  "पता नहीं", "छोड़ो", "छोड़ें", "معلوم نہیں", "چھوڑ",
];

// Returns an option value, SKIP, or null when nothing matched.
export function matchOption(q: GuideQuestion, raw: string): string | null {
  const text = raw.toLowerCase().trim();
  const tokens = tokenize(text);
  if (SKIP_WORDS.some((k) => kwMatch(k, text, tokens))) return SKIP;
  for (const o of q.options) {
    if (o.say.some((k) => kwMatch(k.toLowerCase(), text, tokens))) return o.value;
  }
  return null;
}

export function matchState(raw: string): string | null {
  const text = raw.toLowerCase();
  let best: string | null = null;
  for (const s of INDIA_STATES) {
    if (text.includes(s.toLowerCase()) && (!best || s.length > best.length)) best = s;
  }
  if (best) return best;
  for (const [alias, name] of Object.entries(STATE_ALIASES)) {
    if (text.includes(alias)) return name;
  }
  return null;
}

export function parseAge(raw: string): number | null {
  const m = toAsciiDigits(raw).match(/\d{1,3}/);
  if (!m) return null;
  const n = parseInt(m[0], 10);
  return n >= 0 && n <= 120 ? n : null;
}

// Builds the body for POST /api/v1/guide/match. Skipped questions are left out.
export function buildPayload(a: Answers): Record<string, string | number | boolean> {
  const p: Record<string, string | number | boolean> = {};
  if (typeof a.age === "number") p.age = a.age;
  if (typeof a.state === "string") p.state = a.state;
  if (typeof a.work === "string") p.occupation_status = a.work;
  if (typeof a.income === "string") p.income_range = a.income;
  if (a.disability === "yes") p.has_disability = true;
  if (a.disability === "no") p.has_disability = false;
  if (typeof a.gender === "string") p.gender = a.gender;
  return p;
}
