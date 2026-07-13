/** Logo Graiman en SVG (fondo transparente). Tipografía Didona + swash de la R. */
export function GraimanLogo({ className }: { className?: string }) {
  return (
    <svg
      className={className}
      xmlns="http://www.w3.org/2000/svg"
      viewBox="0 0 460 168"
      role="img"
      aria-label="Graiman"
    >
      {/* Hexágono tipo placa: puntas laterales + vértices suaves */}
      <path
        fill="#008894"
        d="
          M 22 84
          L 68 34
          Q 76 28 86 28
          L 374 28
          Q 384 28 392 34
          L 438 84
          L 392 134
          Q 384 140 374 140
          L 86 140
          Q 76 140 68 134
          Z
        "
      />
      <text
        x="230"
        y="100"
        textAnchor="middle"
        fill="#ffffff"
        fontFamily="Bodoni Moda, Didot, 'Times New Roman', serif"
        fontSize="50"
        fontWeight="700"
        letterSpacing="3.5"
      >
        GRAIMAN
      </text>
      {/* Cola ornamental de la R (bajo A–I) */}
      <path
        fill="#ffffff"
        d="
          M 148 106
          C 172 122, 208 130, 240 122
          C 258 117, 272 108, 282 98
          C 268 114, 246 126, 220 130
          C 188 135, 162 122, 148 106
          Z
        "
      />
    </svg>
  )
}
