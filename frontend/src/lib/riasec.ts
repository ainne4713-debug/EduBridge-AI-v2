export const DIMENSIONS = {
  R: {
    name: "實用型",
    en: "Realistic",
    color: "#2563eb",
    description: "喜歡動手操作、使用工具、接觸實體物品",
  },
  I: {
    name: "研究型",
    en: "Investigative",
    color: "#7c3aed",
    description: "喜歡觀察、分析、研究問題與現象",
  },
  A: {
    name: "藝術型",
    en: "Artistic",
    color: "#ec4899",
    description: "喜歡創作、設計、表達自我想法",
  },
  S: {
    name: "社會型",
    en: "Social",
    color: "#10b981",
    description: "喜歡幫助他人、教導、溝通合作",
  },
  E: {
    name: "企業型",
    en: "Enterprising",
    color: "#f59e0b",
    description: "喜歡領導、決策、影響他人",
  },
  C: {
    name: "事務型",
    en: "Conventional",
    color: "#6b7280",
    description: "喜歡整理資料、遵循規則、注重細節",
  },
} as const;

export type DimensionKey = keyof typeof DIMENSIONS;

// 30 題測驗題目（每個類型 5 題）
export const QUESTIONS: { text: string; dimension: DimensionKey }[] = [
  // R - 實用型
  { text: "我喜歡動手組裝或修理東西", dimension: "R" },
  { text: "我喜歡操作機械設備或工具", dimension: "R" },
  { text: "我喜歡在戶外從事體力活動", dimension: "R" },
  { text: "我喜歡製作模型或手工藝品", dimension: "R" },
  { text: "我喜歡學習如何使用新的科技產品", dimension: "R" },
  // I - 研究型
  { text: "我喜歡探索事物背後的原理", dimension: "I" },
  { text: "我喜歡分析數據找出規律", dimension: "I" },
  { text: "我喜歡閱讀科學或技術類文章", dimension: "I" },
  { text: "我喜歡設計實驗來驗證假設", dimension: "I" },
  { text: "我喜歡解決邏輯性的難題", dimension: "I" },
  // A - 藝術型
  { text: "我喜歡用繪畫或音樂表達想法", dimension: "A" },
  { text: "我喜歡創作故事或寫作", dimension: "A" },
  { text: "我喜歡設計或美化事物的外觀", dimension: "A" },
  { text: "我喜歡嘗試新穎獨特的方式解決問題", dimension: "A" },
  { text: "我喜歡參與戲劇、攝影或影像製作", dimension: "A" },
  // S - 社會型
  { text: "我喜歡教導或指導他人學習", dimension: "S" },
  { text: "我喜歡傾聽別人的想法和困擾", dimension: "S" },
  { text: "我喜歡參與志工或社區服務", dimension: "S" },
  { text: "我喜歡在團隊中與他人合作", dimension: "S" },
  { text: "我覺得幫助他人解決問題很有成就感", dimension: "S" },
  // E - 企業型
  { text: "我喜歡帶領團隊達成目標", dimension: "E" },
  { text: "我喜歡說服別人接受我的想法", dimension: "E" },
  { text: "我喜歡規劃並執行一個專案", dimension: "E" },
  { text: "我喜歡在競爭環境中挑戰自己", dimension: "E" },
  { text: "我喜歡做決定並承擔責任", dimension: "E" },
  // C - 事務型
  { text: "我喜歡整理和分類資料", dimension: "C" },
  { text: "我喜歡按照步驟和規則完成工作", dimension: "C" },
  { text: "我喜歡處理數字和表格", dimension: "C" },
  { text: "我注重工作的準確性和細節", dimension: "C" },
  { text: "我喜歡建立有系統的檔案管理方式", dimension: "C" },
];
