import type { ReactNode } from "react";

// More original illustrations drawn in code (healthcare, housing, finance,
// welcome). Self-contained, same warm palette as Illustration.tsx.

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

function HealthScene() {
  return (
    <Frame
      id="health"
      from="#FFF1F2"
      to="#FECDD3"
      label="A doctor beside a hospital sign and a heart"
    >
      <rect x="0" y="262" width="400" height="38" fill="#FDE68A" />
      <rect x="40" y="48" width="90" height="90" rx="16" fill="#FFFFFF" stroke="#DC2626" strokeWidth="4" />
      <rect x="75" y="66" width="20" height="54" rx="4" fill="#DC2626" />
      <rect x="58" y="83" width="54" height="20" rx="4" fill="#DC2626" />
      <g transform="translate(330 96) scale(1.6)">
        <path d={HEART} fill="#DC2626" />
      </g>
      <polyline
        points="262,206 290,206 302,184 318,228 332,196 342,206 376,206"
        fill="none"
        stroke="#DC2626"
        strokeWidth="4"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <Person
        x={205}
        y={264}
        scale={1.4}
        look={{ skin: "#E0AC69", hair: "#1F1410", shirt: "#F8FAFC", glasses: true }}
      >
        <path
          d="M-14 -46 Q-18 -18 0 -16 Q18 -18 14 -46"
          fill="none"
          stroke="#374151"
          strokeWidth="3"
          strokeLinecap="round"
        />
        <circle cx="0" cy="-14" r="5" fill="#9CA3AF" stroke="#374151" strokeWidth="2" />
        <rect x="18" y="-34" width="12" height="12" rx="3" fill="#DC2626" />
      </Person>
    </Frame>
  );
}

function HousingScene() {
  return (
    <Frame
      id="housing"
      from="#FEF3C7"
      to="#FED7AA"
      label="A family home and a person holding a key"
    >
      <circle cx="340" cy="62" r="22" fill="#F59E0B" />
      <rect x="0" y="262" width="400" height="38" fill="#86EFAC" />
      <rect x="196" y="80" width="22" height="46" fill="#9A3412" />
      <polygon points="46,152 150,70 254,152" fill="#C2410C" />
      <rect x="64" y="150" width="172" height="112" fill="#FFF7ED" stroke="#9A3412" strokeWidth="4" />
      <rect x="128" y="196" width="44" height="66" rx="6" fill="#9A5B2E" />
      <circle cx="164" cy="230" r="3" fill="#F59E0B" />
      <rect x="80" y="170" width="34" height="34" rx="4" fill="#FDE68A" stroke="#9A3412" strokeWidth="3" />
      <rect x="186" y="170" width="34" height="34" rx="4" fill="#FDE68A" stroke="#9A3412" strokeWidth="3" />
      <Person
        x={318}
        y={266}
        scale={1.2}
        look={{ skin: "#C68642", hair: "#1F1410", shirt: "#1F7A4D" }}
      >
        <circle cx="-40" cy="-34" r="8" fill="none" stroke="#F59E0B" strokeWidth="4" />
        <line x1="-34" y1="-30" x2="-18" y2="-18" stroke="#F59E0B" strokeWidth="4" strokeLinecap="round" />
      </Person>
    </Frame>
  );
}

function FinanceScene() {
  const stackA = [0, 1, 2, 3, 4];
  const stackB = [0, 1, 2];
  return (
    <Frame
      id="finance"
      from="#ECFCCB"
      to="#FDE68A"
      label="Savings growing, with coins and a rising arrow"
    >
      <rect x="0" y="262" width="400" height="38" fill="#D9F99D" />
      <polyline
        points="40,130 74,104 98,116 138,72"
        fill="none"
        stroke="#16A34A"
        strokeWidth="6"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <polygon points="150,62 128,66 144,84" fill="#16A34A" />
      <circle cx="300" cy="96" r="38" fill="#FBBF24" stroke="#B45309" strokeWidth="4" />
      <circle cx="300" cy="96" r="28" fill="none" stroke="#B45309" strokeWidth="2" />
      <text
        x="300"
        y="106"
        textAnchor="middle"
        fontSize="28"
        fontWeight="bold"
        fill="#92400E"
        fontFamily="Georgia, serif"
      >
        Rs
      </text>
      {stackA.map((i) => (
        <g key={`a${i}`}>
          <rect x="251" y={248 - i * 14} width="68" height="14" fill="#F59E0B" />
          <ellipse cx="285" cy={248 - i * 14} rx="34" ry="8" fill="#FBBF24" stroke="#B45309" strokeWidth="2" />
        </g>
      ))}
      {stackB.map((i) => (
        <g key={`b${i}`}>
          <rect x="322" y={248 - i * 14} width="52" height="14" fill="#F59E0B" />
          <ellipse cx="348" cy={248 - i * 14} rx="26" ry="7" fill="#FBBF24" stroke="#B45309" strokeWidth="2" />
        </g>
      ))}
      <Person
        x={170}
        y={264}
        scale={1.3}
        look={{ skin: "#C68642", hair: "#1F1410", shirt: "#1F7A4D", glasses: true }}
      />
    </Frame>
  );
}

function WelcomeScene() {
  const flags = [0, 1, 2, 3, 4, 5, 6, 7];
  return (
    <Frame
      id="welcome"
      from="#FFEDD5"
      to="#FDE68A"
      label="A person welcoming you beside a welcome sign"
    >
      <circle cx="352" cy="104" r="20" fill="#F59E0B" />
      <rect x="0" y="262" width="400" height="38" fill="#86EFAC" />
      <path d="M0 30 Q200 74 400 30" fill="none" stroke="#9A3412" strokeWidth="2" />
      {flags.map((i) => {
        const x = 25 + i * 50;
        const t = x / 400;
        const y = 30 * (1 - t) * (1 - t) + 2 * 74 * t * (1 - t) + 30 * t * t;
        return (
          <polygon
            key={i}
            points={`${x - 12},${y} ${x + 12},${y} ${x},${y + 22}`}
            fill={i % 2 === 0 ? "#F59E0B" : "#16A34A"}
          />
        );
      })}
      <rect x="92" y="190" width="8" height="72" fill="#7C4521" />
      <rect x="36" y="140" width="120" height="52" rx="10" fill="#FFFFFF" stroke="#C2410C" strokeWidth="4" />
      <text
        x="96"
        y="174"
        textAnchor="middle"
        fontSize="22"
        fontWeight="bold"
        fill="#9A3412"
        fontFamily="Georgia, serif"
      >
        Welcome
      </text>
      <Person
        x={285}
        y={264}
        scale={1.4}
        look={{ skin: "#C68642", hair: "#1F1410", shirt: "#1F7A4D", style: "long" }}
      >
        <path
          d="M26 -40 Q44 -52 46 -84"
          fill="none"
          stroke="#C68642"
          strokeWidth="9"
          strokeLinecap="round"
        />
        <circle cx="46" cy="-88" r="6" fill="#C68642" />
      </Person>
    </Frame>
  );
}

const SCENES = {
  health: HealthScene,
  housing: HousingScene,
  finance: FinanceScene,
  welcome: WelcomeScene,
} as const;

export type ArtMoreName = keyof typeof SCENES;

export default function IllustrationMore({
  name,
  className = "",
}: {
  name: ArtMoreName;
  className?: string;
}) {
  const Scene = SCENES[name];
  return (
    <div className={className}>
      <Scene />
    </div>
  );
}
