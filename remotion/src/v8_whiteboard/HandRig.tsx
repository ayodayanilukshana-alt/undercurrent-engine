// UNDERCURRENT V8.1 — Realistic Illustrated Whiteboard Artist Hand + Marker Pen

import React from "react";

export const MarkerHand: React.FC<{
  x: number;
  y: number;
  inkColor: string;
  lifted?: boolean;
  opacity?: number;
  scale?: number;
}> = ({ x, y, inkColor, lifted = false, opacity = 1, scale = 1 }) => {
  if (opacity <= 0.02) return null;
  const liftY = lifted ? -18 : 0;
  const liftScale = (lifted ? 1.04 : 1.0) * scale;

  return (
    <g
      transform={`translate(${x.toFixed(1)}, ${(y + liftY).toFixed(1)}) scale(${liftScale})`}
      opacity={opacity}
      style={{ pointerEvents: "none" }}
    >
      <ellipse cx={95} cy={115} rx={88} ry={44} fill="rgba(15,23,42,0.14)" transform="rotate(24, 95, 115)" />
      <g transform="rotate(34)">
        <polygon points="0,0 16,-6 16,6" fill={inkColor} />
        <polygon points="16,-6 44,-13 44,13 16,6" fill="#1e293b" stroke="#0f172a" strokeWidth={2.5} />
        <rect x={44} y={-14} width={155} height={28} rx={6} fill="#f8fafc" stroke="#1e293b" strokeWidth={3} />
        <rect x={68} y={-14} width={34} height={28} fill={inkColor} />
        <rect x={176} y={-14} width={28} height={28} rx={5} fill={inkColor} stroke="#1e293b" strokeWidth={3} />
      </g>
      <g>
        <path
          d="M 52 52 C 72 34, 124 34, 165 62 C 204 88, 224 128, 212 166 C 192 190, 148 192, 108 168 C 72 146, 42 104, 44 74 Z"
          fill="#f1c29b"
          stroke="#2b1e16"
          strokeWidth={4}
          strokeLinejoin="round"
        />
        <path
          d="M 40 36 C 58 24, 92 30, 112 52 C 118 62, 108 76, 94 72 C 74 66, 52 54, 38 46 Z"
          fill="#f6caa6"
          stroke="#2b1e16"
          strokeWidth={3.8}
          strokeLinejoin="round"
        />
        <path
          d="M 46 64 C 66 60, 92 72, 102 92 C 106 106, 92 118, 76 112 C 58 104, 42 84, 40 72 Z"
          fill="#e7b48a"
          stroke="#2b1e16"
          strokeWidth={3.8}
          strokeLinejoin="round"
        />
        <path
          d="M 68 110 C 86 108, 108 122, 114 140 C 102 152, 82 148, 66 134 Z"
          fill="#e2ad82"
          stroke="#2b1e16"
          strokeWidth={3.5}
        />
        <path d="M 176 126 L 268 184 L 222 262 L 132 192 Z" fill="#1e293b" stroke="#0f172a" strokeWidth={4} />
        <line x1={174} y1={134} x2={138} y2={188} stroke="#f8fafc" strokeWidth={6} />
      </g>
    </g>
  );
};
