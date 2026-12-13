/** EduBridge AI 的小雞識別圖案，沿用已確認的首頁原型。 */
export function ChickLogo({ className = "w-6 h-6" }: { className?: string }) {
  return (
    <svg
      viewBox="0 0 64 64"
      className={className}
      xmlns="http://www.w3.org/2000/svg"
      role="img"
      aria-label="戴學士帽的小雞"
    >
      <path
        d="M17 34C17 23 24 17 34 17c12 0 19 9 19 20 0 13-10 20-24 19-13-1-19-8-19-16 0-4 3-6 7-6Z"
        fill="#ffd34d"
        stroke="#20252d"
        strokeWidth="2.4"
        strokeLinejoin="round"
      />
      <path
        d="M19 25 16 15l20-9 23 9-22 10-18-7"
        fill="#2449a8"
        stroke="#20252d"
        strokeWidth="2.2"
        strokeLinejoin="round"
      />
      <path
        d="M25 21v7c6 3 13 3 20-1v-7M55 17v12"
        fill="#2449a8"
        stroke="#20252d"
        strokeWidth="2.2"
        strokeLinecap="round"
      />
      <circle cx="34" cy="35" r="1.9" fill="#20252d" />
      <circle cx="44" cy="34" r="1.9" fill="#20252d" />
      <path
        d="m38 38 7 1-5 4Z"
        fill="#e78a2e"
        stroke="#20252d"
        strokeWidth="1.2"
      />
      <path
        d="M18 42c4 6 11 7 16 3M24 56l-2 4m17-4 2 4"
        fill="none"
        stroke="#20252d"
        strokeWidth="2.2"
        strokeLinecap="round"
      />
    </svg>
  );
}
