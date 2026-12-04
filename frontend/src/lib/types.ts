export type UserOut = {
  id: number;
  email: string;
  full_name: string;
  role: string;
  created_at: string;
};

export type TokenOut = {
  access_token: string;
  token_type: string;
};

export type Dashboard = {
  total_active_schemes: number;
  saved_schemes_count: number;
  applications: {
    total: number;
    by_status: Record<string, number>;
  };
  profile: {
    exists: boolean;
    completeness_percent: number;
    filled_fields: number;
    total_fields: number;
    missing_fields: string[];
  };
  note: string;
};

export type SchemeSummary = {
  id: number;
  slug: string;
  name: string;
  short_description: string;
  category: string;
  level: string;
  department: string | null;
  applicable_states: string[];
  verification_status: string;
  last_verified_date: string | null;
};

export type SchemePage = {
  items: SchemeSummary[];
  total: number;
  page: number;
  page_size: number;
};

export type EligibilityRule = {
  id: number;
  field: string;
  operator: string;
  value: unknown;
  description: string;
  is_mandatory: boolean;
};

export type SchemeDocument = {
  id: number;
  name: string;
  description: string | null;
  is_mandatory: boolean;
};

export type SchemeSource = {
  id: number;
  title: string;
  url: string;
  source_type: string | null;
  retrieved_on: string | null;
};

export type SchemeDetail = SchemeSummary & {
  detailed_benefits: string | null;
  eligibility_text: string | null;
  application_procedure: string | null;
  application_url: string | null;
  info_url: string | null;
  data_source: string | null;
  rules: EligibilityRule[];
  documents: SchemeDocument[];
  sources: SchemeSource[];
};

export type SearchHit = {
  scheme: SchemeSummary;
  similarity: number;
  why: string;
};

export type SearchResponse = {
  query: string;
  hits: SearchHit[];
  note: string;
};

export type SavedScheme = {
  id: number;
  scheme_id: number;
  created_at: string;
  scheme: SchemeSummary;
};
