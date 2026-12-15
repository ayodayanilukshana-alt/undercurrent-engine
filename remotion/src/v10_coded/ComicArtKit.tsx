// UNDERCURRENT V9.5 — Studio-Grade Hand-Drawn Whiteboard Characters & Colored Comic Props
// Crisp #111318 ink outlines, hatched hair shading, bright marker fills (#FFE81A, #EF233C, #2563EB, #22C55E, #F97316).

import React from "react";
import { CharacterPoseId, WhiteboardPropId } from "./types";

const INK = "#111318";

/** Hand-drawn expressive whiteboard comic character (local 0..240 x 0..320 coordinate space) */
export const WhiteboardCharacter: React.FC<{
  pose: CharacterPoseId;
  tieColor?: string;
}> = ({ pose, tieColor = "#2563EB" }) => {
  if (pose === "none") return null;

  const isCelebrate = pose === "celebrate";
  const isShocked = pose === "shocked" || pose === "stressed";
  const isConfused = pose === "confused";
  const isSmug = pose === "smug";

  return (
    <g stroke={INK} strokeLinecap="round" strokeLinejoin="round">
      {/* Ground Desk / Base Line */}
      <path d="M 16 306 Q 120 302 224 306" fill="none" strokeWidth={4.5} />

      {/* Action / Emotion Radiating Lines above Head */}
      {isCelebrate ? (
        <g strokeWidth={4.2}>
          <line x1={62} y1={42} x2={44} y2={16} />
          <line x1={105} y1={28} x2={100} y2={6} />
          <line x1={148} y1={28} x2={156} y2={6} />
          <line x1={186} y1={44} x2={204} y2={18} />
        </g>
      ) : null}
      {isShocked ? (
        <g stroke="#EF233C" strokeWidth={4.2}>
          <path d="M 190 56 Q 204 72 194 84 Q 182 82 190 56 Z" fill="#60A5FA" stroke={INK} strokeWidth={3.5} />
          <line x1={48} y1={44} x2={26} y2={24} />
          <line x1={68} y1={28} x2={58} y2={8} />
        </g>
      ) : null}
      {isConfused ? (
        <g>
          <path d="M 186 44 C 186 24 214 24 214 42 C 214 54 198 56 198 68" fill="none" stroke="#EF233C" strokeWidth={6} />
          <circle cx={198} cy={82} r={4} fill="#EF233C" stroke="none" />
        </g>
      ) : null}

      {/* Torso & Crisp White Shirt */}
      <path
        d={
          isCelebrate
            ? "M 54 304 L 62 214 Q 120 198 178 214 L 186 304 Z"
            : "M 42 304 L 54 212 Q 116 196 172 216 L 182 304 Z"
        }
        fill="#FFFFFF"
        strokeWidth={5.2}
      />
      {/* Shirt Collar & Colored Marker Tie */}
      <path d="M 92 206 L 116 232 L 140 206" fill="#FFFFFF" strokeWidth={4.5} />
      <polygon points="108,224 124,224 130,298 116,304 102,298" fill={tieColor} strokeWidth={4.2} />
      {/* Subtle Hatch Shading on Left Shoulder */}
      <path d="M 58 240 L 70 232 M 56 258 L 70 248 M 54 276 L 68 266" strokeWidth={2.6} opacity={0.65} />

      {/* Arms by Pose */}
      {pose === "idea" ? (
        <>
          {/* Left relaxed arm */}
          <path d="M 54 222 Q 28 258 34 304" fill="#FFFFFF" strokeWidth={5} />
          {/* Right arm raised pointing index finger UP at idea prop! */}
          <path d="M 168 228 Q 204 226 206 176 L 184 176 Q 182 206 164 212" fill="#FFFFFF" strokeWidth={5} />
          {/* Hand pointing up */}
          <path d="M 186 176 L 186 146 Q 186 136 194 136 Q 202 136 202 146 L 202 162 Q 214 162 214 174 L 210 186 Q 198 194 184 186 Z" fill="#FFFFFF" strokeWidth={4.5} />
        </>
      ) : isCelebrate ? (
        <>
          {/* Both arms raised high cheering! */}
          <path d="M 62 222 L 22 142 L 46 130 L 80 202" fill="#FFFFFF" strokeWidth={5} />
          <circle cx={30} cy={126} r={16} fill="#FFFFFF" strokeWidth={4.8} />
          <path d="M 176 222 L 218 142 L 194 130 L 160 202" fill="#FFFFFF" strokeWidth={5} />
          <circle cx={210} cy={126} r={16} fill="#FFFFFF" strokeWidth={4.8} />
        </>
      ) : isShocked ? (
        <>
          {/* Hands raised near cheeks in shock! */}
          <path d="M 54 234 Q 26 208 42 158 L 62 162 Q 52 198 68 216" fill="#FFFFFF" strokeWidth={5} />
          <ellipse cx={50} cy={150} rx={15} ry={20} fill="#FFFFFF" strokeWidth={4.5} />
          <path d="M 172 234 Q 202 208 186 158 L 166 162 Q 176 198 160 216" fill="#FFFFFF" strokeWidth={5} />
          <ellipse cx={178} cy={150} rx={15} ry={20} fill="#FFFFFF" strokeWidth={4.5} />
        </>
      ) : isConfused ? (
        <>
          {/* Hand scratching chin */}
          <path d="M 54 224 Q 28 258 36 304" fill="#FFFFFF" strokeWidth={5} />
          <path d="M 170 230 Q 198 242 164 198 L 146 206 Q 166 228 158 238" fill="#FFFFFF" strokeWidth={5} />
          <circle cx={148} cy={196} r={14} fill="#FFFFFF" strokeWidth={4.5} />
        </>
      ) : (
        /* smug / default crossed arms */
        <path d="M 50 248 Q 116 232 178 248 L 172 276 Q 116 262 54 276 Z" fill="#FFFFFF" strokeWidth={5} />
      )}

      {/* Neck */}
      <rect x={102} y={182} width={28} height={28} rx={8} fill="#FFFFFF" strokeWidth={4.5} />

      {/* Ears */}
      <path d="M 58 122 C 42 122 42 152 60 152" fill="#FFFFFF" strokeWidth={4.6} />
      <path d="M 172 122 C 188 122 188 152 170 152" fill="#FFFFFF" strokeWidth={4.6} />

      {/* Head Outline */}
      <path
        d="M 58 118 C 58 64 172 64 172 118 C 172 168 148 194 115 194 C 82 194 58 168 58 118 Z"
        fill="#FFFFFF"
        strokeWidth={5.5}
      />

      {/* Expressive Spiky Hand-Inked Hair + Hatching */}
      <path
        d="M 56 122 C 48 92 64 62 92 56 C 98 44 126 42 140 54 C 166 48 182 72 174 118 C 162 94 146 84 128 88 C 110 82 92 84 78 96 C 68 104 62 112 56 122 Z"
        fill="#1E2430"
        strokeWidth={5}
      />
      <path d="M 78 72 L 94 64 M 112 64 L 130 58 M 146 68 L 160 76" stroke="#FFFFFF" strokeWidth={2.5} opacity={0.55} />

      {/* Eyebrows */}
      {isShocked ? (
        <>
          <path d="M 80 102 Q 94 90 106 100" fill="none" strokeWidth={5} />
          <path d="M 126 100 Q 138 90 152 102" fill="none" strokeWidth={5} />
        </>
      ) : isConfused ? (
        <>
          <path d="M 80 108 Q 94 98 106 106" fill="none" strokeWidth={5} />
          <path d="M 126 112 L 152 102" fill="none" strokeWidth={5} />
        </>
      ) : isSmug ? (
        <>
          <path d="M 80 108 L 108 112" fill="none" strokeWidth={5} />
          <path d="M 126 106 Q 140 96 154 106" fill="none" strokeWidth={5} />
        </>
      ) : (
        <>
          <path d="M 80 106 Q 94 98 106 104" fill="none" strokeWidth={4.8} />
          <path d="M 126 104 Q 138 98 152 106" fill="none" strokeWidth={4.8} />
        </>
      )}

      {/* Eyes */}
      {isShocked ? (
        <>
          <circle cx={94} cy={126} r={14} fill="#FFFFFF" strokeWidth={4.5} />
          <circle cx={94} cy={126} r={5} fill={INK} />
          <circle cx={138} cy={126} r={14} fill="#FFFFFF" strokeWidth={4.5} />
          <circle cx={138} cy={126} r={5} fill={INK} />
        </>
      ) : (
        <>
          <ellipse cx={94} cy={126} rx={6.5} ry={10} fill={INK} />
          <ellipse cx={138} cy={126} rx={6.5} ry={10} fill={INK} />
          <circle cx={96} cy={122} r={2.2} fill="#FFFFFF" stroke="none" />
          <circle cx={140} cy={122} r={2.2} fill="#FFFFFF" stroke="none" />
        </>
      )}

      {/* Nose */}
      <path d="M 114 134 Q 122 142 114 148" fill="none" strokeWidth={3.8} />

      {/* Expressive Mouth */}
      {isShocked ? (
        <ellipse cx={116} cy={168} rx={16} ry={14} fill="#1E2430" strokeWidth={4.5} />
      ) : isConfused ? (
        <path d="M 98 168 Q 114 162 132 170" fill="none" strokeWidth={4.8} />
      ) : isSmug ? (
        <path d="M 96 164 Q 122 176 142 158" fill="none" strokeWidth={4.8} />
      ) : (
        /* Big happy open cartoon smile like image_3c0382.png! */
        <path d="M 92 156 Q 116 160 140 156 C 138 180 94 180 92 156 Z" fill="#1E2430" strokeWidth={4.5} />
      )}
    </g>
  );
};

/** 16 Crisp Colored Hand-Drawn Whiteboard Props (local 0..340 x 0..340 coordinate space) */
export const WhiteboardProp: React.FC<{ prop: WhiteboardPropId }> = ({ prop }) => {
  switch (prop) {
    case "gears":
      return (
        <g stroke={INK} strokeWidth={5.5} strokeLinecap="round" strokeLinejoin="round">
          {/* Big Center Blue Gear */}
          <g transform="translate(175, 165)">
            <path
              d="M -20 -82 L 20 -82 L 26 -62 L 46 -54 L 64 -66 L 84 -46 L 72 -28 L 78 -8 L 96 2 L 96 32 L 76 40 L 68 58 L 80 76 L 58 94 L 40 82 L 20 88 L 10 104 L -20 104 L -28 84 L -48 76 L -66 86 L -84 66 L -72 48 L -78 28 L -96 18 L -96 -12 L -76 -20 L -68 -38 L -80 -56 L -58 -76 L -40 -64 L -22 -70 Z"
              fill="#3B82F6"
              transform="scale(0.82)"
            />
            <circle cx={0} cy={8} r={26} fill="#FFFFFF" />
          </g>
          {/* Left Red Gear */}
          <g transform="translate(80, 210)">
            <circle r={44} fill="#EF233C" strokeDasharray="16 10" strokeWidth={12} />
            <circle r={38} fill="#EF233C" />
            <circle r={15} fill="#FFFFFF" />
          </g>
          {/* Right Green Gear */}
          <g transform="translate(264, 218)">
            <circle r={38} fill="#22C55E" strokeDasharray="14 9" strokeWidth={11} />
            <circle r={32} fill="#22C55E" />
            <circle r={13} fill="#FFFFFF" />
          </g>
          {/* Curved Motion Arrows */}
          <path d="M 102 68 Q 175 26 248 64" fill="none" strokeWidth={5.5} />
          <path d="M 234 52 L 250 65 L 230 72" fill="none" strokeWidth={5.5} />
          <path d="M 246 286 Q 175 318 104 282" fill="none" strokeWidth={5.5} />
          <path d="M 120 276 L 102 282 L 114 298" fill="none" strokeWidth={5.5} />
          <path d="M 60 326 Q 170 318 282 326" fill="none" strokeWidth={4.5} />
        </g>
      );

    case "lightbulb":
      return (
        <g stroke={INK} strokeWidth={5.5} strokeLinecap="round" strokeLinejoin="round">
          <path d="M 122 212 C 92 184 84 146 98 110 C 114 72 152 58 176 58 C 216 58 250 92 250 134 C 250 166 234 192 214 212 Z" fill="#FFE81A" />
          <rect x={132} y={212} width={76} height={24} rx={6} fill="#CBD5E1" />
          <rect x={138} y={236} width={64} height={20} rx={6} fill="#94A3B8" />
          <path d="M 152 256 L 188 256 L 178 272 L 162 272 Z" fill="#64748B" />
          <path d="M 156 210 L 156 154 Q 170 136 184 154 L 184 210" fill="none" strokeWidth={4.5} />
          {/* Spark Rays */}
          <line x1={170} y1={14} x2={170} y2={42} strokeWidth={6} />
          <line x1={82} y1={42} x2={102} y2={64} strokeWidth={6} />
          <line x1={258} y1={42} x2={238} y2={64} strokeWidth={6} />
          <line x1={42} y1={126} x2={72} y2={126} strokeWidth={6} />
          <line x1={298} y1={126} x2={268} y2={126} strokeWidth={6} />
          <line x1={62} y1={198} x2={86} y2={182} strokeWidth={6} />
          <line x1={278} y1={198} x2={254} y2={182} strokeWidth={6} />
        </g>
      );

    case "chart_up_laptop":
      return (
        <g stroke={INK} strokeWidth={5} strokeLinecap="round" strokeLinejoin="round">
          {/* Rising Hatched Bars */}
          <rect x={120} y={196} width={34} height={68} fill="#CBD5E1" />
          <rect x={166} y={154} width={34} height={110} fill="#94A3B8" />
          <rect x={212} y={108} width={34} height={156} fill="#64748B" />
          <rect x={258} y={62} width={34} height={202} fill="#22C55E" />
          {/* Bold Rising Green Arrow */}
          <path d="M 74 218 Q 186 168 276 34" fill="none" stroke="#22C55E" strokeWidth={13} />
          <path d="M 74 218 Q 186 168 276 34" fill="none" stroke={INK} strokeWidth={3.5} />
          <polygon points="284,22 252,44 278,60" fill="#22C55E" stroke={INK} strokeWidth={4.5} />
          {/* Clean Whiteboard Laptop in Foreground */}
          <rect x={44} y={208} width={174} height={106} rx={10} fill="#FFFFFF" />
          <circle cx={131} cy={260} r={12} fill="#E2E8F0" />
          <path d="M 22 314 L 242 314 L 230 326 L 34 326 Z" fill="#CBD5E1" />
        </g>
      );

    case "chart_crash":
      return (
        <g stroke={INK} strokeWidth={5.5} strokeLinecap="round" strokeLinejoin="round">
          <path d="M 38 42 L 38 292 L 312 292" fill="none" strokeWidth={6.5} />
          <rect x={68} y={92} width={44} height={200} fill="#60A5FA" />
          <rect x={130} y={134} width={44} height={158} fill="#FFE81A" />
          <rect x={192} y={198} width={44} height={94} fill="#F97316" />
          <rect x={254} y={252} width={44} height={40} fill="#EF233C" />
          <path d="M 68 62 L 154 114 L 208 98 L 286 242" fill="none" stroke="#EF233C" strokeWidth={12} />
          <polygon points="296,258 262,240 288,220" fill="#EF233C" />
        </g>
      );

    case "cobra_coins":
      return (
        <g stroke={INK} strokeWidth={5.5} strokeLinecap="round" strokeLinejoin="round">
          {/* Gold Coins Stack */}
          <ellipse cx={104} cy={276} rx={58} ry={20} fill="#FACC15" />
          <rect x={46} y={232} width={116} height={44} fill="#FFE81A" />
          <ellipse cx={104} cy={232} rx={58} ry={20} fill="#FEF08A" />
          {/* Coiled Vibrant Green Cobra */}
          <path d="M 164 282 C 110 282 118 228 176 228 C 242 228 242 282 178 282 Z" fill="#22C55E" />
          <path d="M 192 232 C 194 176 164 134 202 86 C 234 54 274 74 268 118 C 262 152 224 166 218 228 Z" fill="#16A34A" />
          <ellipse cx={232} cy={104} rx={26} ry={34} fill="#86EFAC" />
          <circle cx={222} cy={88} r={6} fill="#EF233C" />
          <circle cx={244} cy={88} r={6} fill="#EF233C" />
          {/* Red Forked Tongue */}
          <path d="M 234 116 L 234 142 L 224 154 M 234 142 L 244 154" fill="none" stroke="#EF233C" strokeWidth={5} />
        </g>
      );

    case "keyboard_jam":
      return (
        <g stroke={INK} strokeWidth={5} strokeLinecap="round" strokeLinejoin="round">
          <rect x={28} y={132} width={284} height={154} rx={18} fill="#334155" />
          {[0, 1, 2, 3, 4, 5].map((c) => (
            <rect key={`r1${c}`} x={46 + c * 42} y={152} width={34} height={32} rx={6} fill={c === 1 || c === 4 ? "#FFE81A" : "#FFFFFF"} />
          ))}
          {[0, 1, 2, 3, 4, 5].map((c) => (
            <rect key={`r2${c}`} x={56 + c * 40} y={194} width={32} height={32} rx={6} fill={c === 2 ? "#EF233C" : "#FFFFFF"} />
          ))}
          <rect x={86} y={238} width={168} height={28} rx={6} fill="#FFE81A" />
          {/* Big Red X Jam Burst Above */}
          <circle cx={170} cy={76} r={44} fill="#EF233C" />
          <path d="M 150 56 L 190 96 M 190 56 L 150 96" stroke="#FFFFFF" strokeWidth={10} />
        </g>
      );

    case "mountain_peak":
      return (
        <g stroke={INK} strokeWidth={5.5} strokeLinecap="round" strokeLinejoin="round">
          <path d="M 24 294 L 316 294" strokeWidth={6} />
          {/* Steep Mountain Peak -> Deep Valley -> Rising Slope */}
          <path d="M 32 292 L 116 68 L 194 268 L 308 128 L 308 292 Z" fill="#BAE6FD" />
          <path d="M 32 292 L 116 68 L 160 184 L 74 184 Z" fill="#FFE81A" />
          <path d="M 32 292 L 116 68 L 194 268 L 308 128" fill="none" stroke="#EF233C" strokeWidth={9} />
          {/* Red Flag at Peak */}
          <line x1={116} y1={68} x2={116} y2={24} strokeWidth={5} />
          <polygon points="116,24 162,38 116,52" fill="#EF233C" />
        </g>
      );

    case "iceberg":
      return (
        <g stroke={INK} strokeWidth={5.5} strokeLinecap="round" strokeLinejoin="round">
          <rect x={16} y={132} width={308} height={190} rx={12} fill="#DBEAFE" stroke="none" />
          <polygon points="112,132 164,34 224,132" fill="#FFFFFF" />
          <polygon points="112,132 52,216 92,306 184,322 276,268 292,194 224,132" fill="#3B82F6" />
          <path d="M 16 132 Q 92 118 170 132 T 324 132" fill="none" stroke="#1D4ED8" strokeWidth={7} />
        </g>
      );

    case "brain_sparks":
      return (
        <g stroke={INK} strokeWidth={5.5} strokeLinecap="round" strokeLinejoin="round">
          <path d="M 168 92 C 110 72 62 112 68 170 C 72 226 122 252 168 238 Z" fill="#FCA5A5" />
          <path d="M 172 92 C 230 72 278 112 272 170 C 268 226 218 252 172 238 Z" fill="#93C5FD" />
          <path d="M 102 146 Q 134 134 146 164 M 236 146 Q 204 134 192 164 M 110 198 Q 140 190 150 212" fill="none" strokeWidth={4.5} />
          <polygon points="178,24 146,84 174,84 158,136 206,68 176,68" fill="#FFE81A" />
        </g>
      );

    case "scales":
      return (
        <g stroke={INK} strokeWidth={5.5} strokeLinecap="round" strokeLinejoin="round">
          <line x1={170} y1={56} x2={170} y2={292} strokeWidth={8} />
          <rect x={92} y={286} width={156} height={24} rx={8} fill="#64748B" />
          <line x1={54} y1={134} x2={286} y2={84} strokeWidth={8} />
          <path d="M 54 134 L 28 214 L 82 214 Z" fill="none" />
          <path d="M 22 214 Q 55 248 88 214 Z" fill="#EF233C" />
          <path d="M 286 84 L 260 164 L 314 164 Z" fill="none" />
          <path d="M 254 164 Q 287 198 320 164 Z" fill="#22C55E" />
        </g>
      );

    case "magnifying_eye":
      return (
        <g stroke={INK} strokeWidth={5.5} strokeLinecap="round" strokeLinejoin="round">
          <line x1={212} y1={212} x2={298} y2={298} strokeWidth={24} />
          <line x1={214} y1={214} x2={294} y2={294} stroke="#EF233C" strokeWidth={12} />
          <circle cx={146} cy={146} r={96} fill="#E0F2FE" strokeWidth={10} />
          <path d="M 76 146 Q 146 88 216 146 Q 146 204 76 146 Z" fill="#FFFFFF" />
          <circle cx={146} cy={146} r={32} fill="#2563EB" />
          <circle cx={146} cy={146} r={14} fill={INK} />
        </g>
      );

    case "clock_trap":
      return (
        <g stroke={INK} strokeWidth={5.5} strokeLinecap="round" strokeLinejoin="round">
          <circle cx={170} cy={176} r={104} fill="#EF233C" />
          <circle cx={170} cy={176} r={82} fill="#FFFFFF" />
          <line x1={170} y1={176} x2={170} y2={116} strokeWidth={8} />
          <line x1={170} y1={176} x2={224} y2={192} stroke="#EF233C" strokeWidth={7} />
          <circle cx={170} cy={176} r={10} fill={INK} />
          <path d="M 88 76 L 118 54 M 252 76 L 222 54" strokeWidth={9} />
        </g>
      );

    case "rocket":
      return (
        <g stroke={INK} strokeWidth={5.5} strokeLinecap="round" strokeLinejoin="round">
          <path d="M 170 28 C 218 82 226 168 214 232 L 126 232 C 114 168 122 82 170 28 Z" fill="#FFFFFF" />
          <path d="M 142 84 L 198 84 C 190 58 180 40 170 28 C 160 40 150 58 142 84 Z" fill="#EF233C" />
          <circle cx={170} cy={144} r={26} fill="#38BDF8" />
          <polygon points="124,186 78,242 126,232" fill="#EF233C" />
          <polygon points="216,186 262,242 214,232" fill="#EF233C" />
          <polygon points="142,232 170,312 198,232" fill="#FFE81A" />
        </g>
      );

    case "dominoes":
      return (
        <g stroke={INK} strokeWidth={5.5} strokeLinecap="round" strokeLinejoin="round">
          <g transform="rotate(14, 92, 260)">
            <rect x={56} y={96} width={58} height={164} rx={8} fill="#3B82F6" />
          </g>
          <g transform="rotate(28, 174, 268)">
            <rect x={144} y={108} width={58} height={164} rx={8} fill="#FFE81A" />
          </g>
          <g transform="rotate(52, 250, 276)">
            <rect x={222} y={124} width={58} height={164} rx={8} fill="#EF233C" />
          </g>
          <path d="M 28 296 L 316 296" strokeWidth={6} />
        </g>
      );

    case "lock_chain":
      return (
        <g stroke={INK} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round">
          <path d="M 114 152 L 114 102 C 114 58 226 58 226 102 L 226 152" fill="none" stroke="#64748B" strokeWidth={20} />
          <path d="M 114 152 L 114 102 C 114 58 226 58 226 102 L 226 152" fill="none" stroke={INK} strokeWidth={5} />
          <rect x={76} y={146} width={188} height={148} rx={18} fill="#FFE81A" />
          <circle cx={170} cy={208} r={20} fill={INK} />
          <rect x={162} y={216} width={16} height={42} rx={4} fill={INK} />
        </g>
      );

    default:
      /* crowd_spotlight */
      return (
        <g stroke={INK} strokeWidth={5} strokeLinecap="round" strokeLinejoin="round">
          <polygon points="170,22 68,294 272,294" fill="rgba(255,232,26,0.45)" stroke="none" />
          <circle cx={170} cy={146} r={34} fill="#3B82F6" />
          <path d="M 122 292 L 134 196 Q 170 184 206 196 L 218 292 Z" fill="#3B82F6" />
          <circle cx={72} cy={198} r={24} fill="#CBD5E1" />
          <circle cx={268} cy={198} r={24} fill="#CBD5E1" />
          <path d="M 32 296 L 308 296" strokeWidth={6} />
        </g>
      );
  }
};
