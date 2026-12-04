import type { ReactNode } from "react";

// Original flat illustrations drawn in code, so there are no image files and no
// licensing questions. Warm palette: saffron, marigold, leaf green, terracotta.

type Look = {
  skin: string;
  hair: string;
  shirt: string;
  style?: "short" | "long";
  glasses?: boolean;
};

const HEART = "M0 10 C-22 -4 -16 -26 0 -14 C16 -26 22 -4 0 10 Z";

function Person({
  x,
  y,
  scale = 1,
  look,
  children,
}: {
  x: number;
  y: number;
  scale?: number;
  look: Look;
  children?: ReactNode;
}) {
  const { skin, hair, shirt, style = "short", glasses = false } = look;
  return (
    <g transform={`translate(${x} ${y}) scale(${scale})`}>
      {style === "long" && (
        <path d="M-26 -74 Q-31 -46 -22 -38 L22 -38 Q31 -46 26 -74 Z" fill={hair} />
      )}
      <path d="M-36 0 Q-36 -46 0 -46 Q36 -46 36 0 Z" fill={shirt} />
      <rect x="-7" y="-54" width="14" height="12" rx="4" fill={skin} />
      <circle cx="0" cy="-74" r="22" fill={skin} />
      <path d="M-23 -76 Q-24 -99 0 -99 Q24 -99 23 -76 Q10 -90 -23 -76 Z" fill={hair} />
      <circle cx="-8" cy="-73" r="2.2" fill="#3B2418" />
      <circle cx="8" cy="-73" r="2.2" fill="#3B2418" />
      <path
        d="M-7 -64 Q0 -58 7 -64"
        fill="none"
        stroke="#3B2418"
        strokeWidth="2"
        strokeLinecap="round"
      />
      {glasses && (
        <g fill="none" stroke="#3B2418" strokeWidth="1.6">
          <circle cx="-8" cy="-73" r="6" />
          <circle cx="8" cy="-73" r="6" />
          <path d="M-2 -73 H2" />
        </g>
      )}
      {children}
    </g>
  );
}

function Frame({
  id,
  from,
  to,
  label,
  children,
}: {
  id: string;
  from: string;
  to: string;
  label: string;
  children: ReactNode;
}) {
  return (
    <svg
      viewBox="0 0 400 300"
      role="img"
      aria-label={label}
      className="block h-full w-full"
    >
      <defs>
        <linearGradient id={`bg-${id}`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={from} />
          <stop offset="1" stopColor={to} />
        </linearGradient>
        <clipPath id={`clip-${id}`}>
          <rect width="400" height="300" rx="24" />
        </clipPath>
      </defs>
      <g clipPath={`url(#clip-${id})`}>
        <rect width="400" height="300" fill={`url(#bg-${id})`} />
        {children}
      </g>
    </svg>
  );
}

function WorkScene() {
  return (
    <Frame
      id="work"
      from="#FFEDD5"
      to="#FED7AA"
      label="A young professional working on a laptop"
    >
      <rect x="36" y="40" width="96" height="86" rx="10" fill="#FFF7ED" stroke="#C2410C" strokeWidth="4" />
      <circle cx="84" cy="78" r="16" fill="#F59E0B" />
      <path d="M40 120 Q68 96 98 112 T128 108 V122 H40 Z" fill="#86EFAC" />
      <rect x="300" y="132" width="18" height="38" rx="3" fill="#F59E0B" />
      <rect x="326" y="110" width="18" height="60" rx="3" fill="#16A34A" />
      <rect x="352" y="84" width="18" height="86" rx="3" fill="#C2410C" />
      <Person
        x={200}
        y={218}
        scale={1.35}
        look={{ skin: "#E0AC69", hair: "#1F1410", shirt: "#1F7A4D" }}
      />
      <rect x="50" y="216" width="300" height="14" rx="6" fill="#9A5B2E" />
      <rect x="70" y="230" width="10" height="56" fill="#7C4521" />
      <rect x="320" y="230" width="10" height="56" fill="#7C4521" />
      <rect x="146" y="208" width="108" height="8" rx="4" fill="#374151" />
      <rect x="158" y="150" width="84" height="58" rx="6" fill="#1F2937" />
      <polyline
        points="170,195 190,180 205,188 228,164"
        fill="none"
        stroke="#34D399"
        strokeWidth="4"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <circle cx="228" cy="164" r="4" fill="#34D399" />
      <rect x="282" y="196" width="18" height="20" rx="4" fill="#FFF7ED" stroke="#C2410C" strokeWidth="2" />
      <rect x="84" y="190" width="26" height="26" rx="4" fill="#C2410C" />
      <ellipse cx="90" cy="184" rx="6" ry="14" fill="#16A34A" transform="rotate(-25 90 184)" />
      <ellipse cx="104" cy="184" rx="6" ry="14" fill="#22C55E" transform="rotate(25 104 184)" />
    </Frame>
  );
}

function StudentScene() {
  const sparkles = [
    { x: 60, y: 60 },
    { x: 330, y: 70 },
    { x: 92, y: 130 },
    { x: 350, y: 150 },
  ];
  return (
    <Frame
      id="student"
      from="#FEF3C7"
      to="#FDBA74"
      label="A student in a graduation cap with books"
    >
      {sparkles.map((s, i) => (
        <path
          key={i}
          d={`M${s.x} ${s.y - 9} L${s.x + 3} ${s.y - 3} L${s.x + 9} ${s.y} L${s.x + 3} ${s.y + 3} L${s.x} ${s.y + 9} L${s.x - 3} ${s.y + 3} L${s.x - 9} ${s.y} L${s.x - 3} ${s.y - 3} Z`}
          fill="#F59E0B"
        />
      ))}
      <rect x="0" y="262" width="400" height="38" fill="#FDE68A" />
      <rect x="290" y="246" width="84" height="16" rx="3" fill="#1F7A4D" />
      <rect x="298" y="230" width="72" height="16" rx="3" fill="#F59E0B" />
      <rect x="294" y="214" width="78" height="16" rx="3" fill="#C2410C" />
      <Person
        x={190}
        y={262}
        scale={1.45}
        look={{ skin: "#C68642", hair: "#1F1410", shirt: "#C2410C", style: "long" }}
      >
        <path d="M-16 -92 V-84 Q0 -78 16 -84 V-92 Z" fill="#374151" />
        <polygon points="-32,-98 0,-112 32,-98 0,-84" fill="#1F2937" />
        <line x1="28" y1="-99" x2="30" y2="-78" stroke="#F59E0B" strokeWidth="2.5" />
        <circle cx="30" cy="-76" r="3" fill="#F59E0B" />
        <rect x="-22" y="-30" width="44" height="30" rx="3" fill="#FFF7ED" stroke="#9A3412" strokeWidth="2" />
        <line x1="0" y1="-30" x2="0" y2="0" stroke="#9A3412" strokeWidth="2" />
      </Person>
    </Frame>
  );
}

function FarmerScene() {
  const crops = [40, 75, 110, 285, 320, 355];
  const rays = [0, 45, 90, 135, 180, 225, 270, 315];
  return (
    <Frame
      id="farmer"
      from="#FEF9C3"
      to="#FDE68A"
      label="A farmer standing in a green field under the sun"
    >
      <g stroke="#F59E0B" strokeWidth="4" strokeLinecap="round">
        {rays.map((angle) => {
          const rad = (angle * Math.PI) / 180;
          return (
            <line
              key={angle}
              x1={320 + 32 * Math.cos(rad)}
              y1={70 + 32 * Math.sin(rad)}
              x2={320 + 46 * Math.cos(rad)}
              y2={70 + 46 * Math.sin(rad)}
            />
          );
        })}
      </g>
      <circle cx="320" cy="70" r="24" fill="#F59E0B" />
      <path d="M0 210 Q100 160 200 205 T400 190 V300 H0 Z" fill="#86EFAC" />
      <path d="M0 252 Q120 216 240 246 T400 236 V300 H0 Z" fill="#22C55E" />
      {crops.map((cx) => (
        <g key={cx}>
          <line x1={cx} y1="282" x2={cx} y2="250" stroke="#15803D" strokeWidth="3" />
          <ellipse cx={cx} cy="243" rx="5" ry="11" fill="#EAB308" />
        </g>
      ))}
      <Person
        x={190}
        y={272}
        scale={1.45}
        look={{ skin: "#8D5524", hair: "#1F1410", shirt: "#F8FAFC" }}
      >
        <ellipse cx="0" cy="-93" rx="36" ry="7" fill="#E5B94A" />
        <path d="M-19 -95 Q0 -121 19 -95 Z" fill="#E5B94A" />
      </Person>
    </Frame>
  );
}

function SeniorScene() {
  return (
    <Frame
      id="senior"
      from="#FFEDD5"
      to="#FCD34D"
      label="A senior citizen with a walking stick"
    >
      <circle cx="334" cy="62" r="22" fill="#F59E0B" />
      <rect x="0" y="262" width="400" height="38" fill="#86EFAC" />
      <rect x="50" y="160" width="14" height="104" fill="#7C4521" />
      <circle cx="57" cy="145" r="38" fill="#16A34A" />
      <circle cx="30" cy="172" r="28" fill="#22C55E" />
      <circle cx="86" cy="172" r="28" fill="#4ADE80" />
      <g transform="translate(336 168) scale(1.4)">
        <path d={HEART} fill="#DC2626" />
      </g>
      <Person
        x={206}
        y={264}
        scale={1.45}
        look={{ skin: "#E0AC69", hair: "#E5E7EB", shirt: "#9A3412", glasses: true }}
      />
      <path
        d="M282 268 V198 Q282 184 296 184"
        fill="none"
        stroke="#7C4521"
        strokeWidth="6"
        strokeLinecap="round"
      />
    </Frame>
  );
}

function EntrepreneurScene() {
  const stripes = [0, 1, 2, 3, 4, 5, 6];
  return (
    <Frame
      id="entrepreneur"
      from="#FFF7ED"
      to="#FDBA74"
      label="A woman running a small shop"
    >
      {stripes.map((i) => (
        <g key={i}>
          <rect
            x={60 + i * 40}
            y="40"
            width="40"
            height="40"
            fill={i % 2 === 0 ? "#F59E0B" : "#FFF7ED"}
          />
          <circle
            cx={80 + i * 40}
            cy="80"
            r="20"
            fill={i % 2 === 0 ? "#F59E0B" : "#FFF7ED"}
          />
        </g>
      ))}
      <rect x="64" y="90" width="6" height="180" fill="#9A5B2E" />
      <rect x="330" y="90" width="6" height="180" fill="#9A5B2E" />
      <Person
        x={200}
        y={262}
        scale={1.35}
        look={{ skin: "#C68642", hair: "#1F1410", shirt: "#1F7A4D", style: "long" }}
      />
      <rect x="70" y="222" width="260" height="50" rx="8" fill="#9A5B2E" />
      <rect x="62" y="214" width="276" height="12" rx="6" fill="#7C4521" />
      <rect x="92" y="192" width="22" height="22" rx="5" fill="#C2410C" />
      <rect x="122" y="198" width="18" height="16" rx="4" fill="#16A34A" />
      <rect x="262" y="190" width="26" height="24" rx="4" fill="#F59E0B" />
      <rect x="296" y="198" width="20" height="16" rx="4" fill="#C2410C" />
    </Frame>
  );
}

function FamilyScene() {
  return (
    <Frame
      id="family"
      from="#FFEDD5"
      to="#FECACA"
      label="A family in front of their home, with a heart above"
    >
      <rect x="0" y="250" width="400" height="50" fill="#86EFAC" />
      <polygon points="108,138 200,72 292,138" fill="#C2410C" />
      <rect x="120" y="136" width="160" height="114" fill="#FFF7ED" stroke="#9A3412" strokeWidth="4" />
      <rect x="182" y="186" width="36" height="64" rx="6" fill="#9A5B2E" />
      <rect x="136" y="158" width="30" height="30" rx="4" fill="#FDE68A" stroke="#9A3412" strokeWidth="3" />
      <rect x="234" y="158" width="30" height="30" rx="4" fill="#FDE68A" stroke="#9A3412" strokeWidth="3" />
      <g transform="translate(200 50) scale(1.1)">
        <path d={HEART} fill="#DC2626" />
      </g>
      <Person
        x={84}
        y={270}
        scale={1.1}
        look={{ skin: "#E0AC69", hair: "#1F1410", shirt: "#1F7A4D", style: "long" }}
      />
      <Person
        x={318}
        y={270}
        scale={0.85}
        look={{ skin: "#C68642", hair: "#3B2418", shirt: "#F59E0B" }}
      />
    </Frame>
  );
}

const SCENES = {
  work: WorkScene,
  student: StudentScene,
  farmer: FarmerScene,
  senior: SeniorScene,
  entrepreneur: EntrepreneurScene,
  family: FamilyScene,
} as const;

export type ArtName = keyof typeof SCENES;

export default function Illustration({
  name,
  className = "",
}: {
  name: ArtName;
  className?: string;
}) {
  const Scene = SCENES[name];
  return (
    <div className={className}>
      <Scene />
    </div>
  );
}
