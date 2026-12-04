import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { SpreadsheetFile, Workbook } from "@oai/artifact-tool";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const repoRoot = path.resolve(__dirname, "../..");
const outputPath = path.join(__dirname, "智语课堂_模块库填写模板.xlsx");
const logoPath = path.join(repoRoot, "assets", "brand", "zhiyu-classroom-logo-primary-dark.png");

const colors = {
  brand900: "#142B6F",
  brand700: "#2449B8",
  brand600: "#2F5BFF",
  brand500: "#4D78FF",
  brand100: "#EAF0FF",
  cyan: "#14B8D4",
  cyanSoft: "#E8FAFD",
  green: "#2FA36B",
  greenSoft: "#EAF7F0",
  amber: "#F5A524",
  amberSoft: "#FFF4E0",
  violet: "#7A6FF0",
  violetSoft: "#F0EEFF",
  textPrimary: "#162033",
  textSecondary: "#5E6B82",
  textTertiary: "#8C96A8",
  border: "#E6EAF2",
  borderStrong: "#D7DDE8",
  page: "#F6F8FC",
  surface: "#FFFFFF",
  surfaceAlt: "#F1F4FA",
};

const workbook = Workbook.create();
const main = workbook.worksheets.add("模块库填写");
const matrix = workbook.worksheets.add("阶段能力矩阵");
const guide = workbook.worksheets.add("填写说明&选项");

const sheets = [main, matrix, guide];
for (const sheet of sheets) {
  sheet.showGridLines = false;
}

function fmt(range, options = {}) {
  range.format = {
    font: {
      name: "Microsoft YaHei",
      color: colors.textPrimary,
      size: 10,
      ...(options.font || {}),
    },
    fill: options.fill,
    wrapText: options.wrapText ?? true,
    horizontalAlignment: options.horizontalAlignment || "left",
    verticalAlignment: options.verticalAlignment || "middle",
  };
  if (options.numberFormat) range.format.numberFormat = options.numberFormat;
  if (options.columnWidthPx) range.format.columnWidthPx = options.columnWidthPx;
  if (options.rowHeightPx) range.format.rowHeightPx = options.rowHeightPx;
}

function setWidths(sheet, widths, rows = 150) {
  widths.forEach((width, col) => {
    sheet.getRangeByIndexes(0, col, rows, 1).format.columnWidthPx = width;
  });
}

function mergeSet(sheet, address, value, options = {}) {
  const range = sheet.getRange(address);
  range.merge();
  range.values = [[value]];
  fmt(range, options);
  return range;
}

function mergeFormula(sheet, address, formula, options = {}) {
  const range = sheet.getRange(address);
  range.merge();
  range.formulas = [[formula]];
  fmt(range, options);
  return range;
}

function addListValidation(sheet, address, values) {
  sheet.getRange(address).dataValidation = {
    rule: { type: "list", values },
  };
}

function addContainsFormat(range, text, fill, fontColor) {
  try {
    range.conditionalFormats.add("containsText", {
      text,
      format: {
        fill,
        font: { color: fontColor, bold: true },
      },
    });
  } catch (error) {
    console.warn(`Conditional format skipped for ${text}: ${error.message}`);
  }
}

async function addLogoImage(sheet, anchor = { row: 0, col: 13 }, size = { widthPx: 190, heightPx: 56 }) {
  try {
    const logoBytes = await fs.readFile(logoPath);
    const dataUrl = `data:image/png;base64,${logoBytes.toString("base64")}`;
    sheet.images.add({
      dataUrl,
      anchor: {
        from: anchor,
        extent: size,
      },
    });
  } catch (error) {
    console.warn(`Logo skipped: ${error.message}`);
  }
}

// Main sheet
setWidths(main, [86, 92, 118, 160, 210, 210, 140, 190, 190, 190, 126, 90, 90, 112, 90, 110, 220], 135);

fmt(main.getRange("A1:Q135"), { fill: colors.page });
mergeSet(main, "A1:M1", "智语课堂 模块库填写模板", {
  fill: colors.page,
  font: { size: 22, bold: true, color: colors.brand900 },
  rowHeightPx: 42,
});
mergeSet(main, "A2:M2", "用于产品组沉淀课前 / 课中 / 课后教学模块，并按听力、口语、阅读、写作、综合能力归类。", {
  fill: colors.page,
  font: { size: 11, color: colors.textSecondary },
  rowHeightPx: 30,
});
await addLogoImage(main);

const cardRanges = [
  ["A3:C5", "模块总数", "=COUNTIF($D$9:$D$128,\"<>\")", "按模块名称计数", colors.surface, colors.brand700],
  ["D3:F5", "课前模块", "=COUNTIFS($B$9:$B$128,\"课前\",$D$9:$D$128,\"<>\")", "目标、材料、预习与方案准备", colors.brand100, colors.brand700],
  ["G3:I5", "课中模块", "=COUNTIFS($B$9:$B$128,\"课中\",$D$9:$D$128,\"<>\")", "互动、讲解、实时辅助与课堂产出", colors.amberSoft, "#9A5B00"],
  ["J3:L5", "课后模块", "=COUNTIFS($B$9:$B$128,\"课后\",$D$9:$D$128,\"<>\")", "复盘、反馈、评价与迭代", colors.greenSoft, colors.green],
  ["M3:Q5", "待补全", "=COUNTIFS($D$9:$D$128,\"<>\",$P$9:$P$128,\"待补充\")", "产品组后续重点补齐项", colors.cyanSoft, "#0B7D91"],
];

for (const [address, label, formula, note, fill, accent] of cardRanges) {
  const [start, end] = address.split(":");
  const startCol = start.match(/[A-Z]+/)[0];
  const endCol = end.match(/[A-Z]+/)[0];
  const rowTop = Number(start.match(/\d+/)[0]);
  mergeSet(main, `${startCol}${rowTop}:${endCol}${rowTop}`, label, {
    fill,
    font: { size: 10, bold: true, color: colors.textSecondary },
  });
  mergeFormula(main, `${startCol}${rowTop + 1}:${endCol}${rowTop + 1}`, formula, {
    fill,
    font: { size: 18, bold: true, color: accent },
    horizontalAlignment: "center",
  });
  mergeSet(main, `${startCol}${rowTop + 2}:${endCol}${rowTop + 2}`, note, {
    fill,
    font: { size: 9, color: colors.textSecondary },
  });
}

mergeSet(main, "A7:Q7", "模块库主填写表", {
  fill: colors.brand900,
  font: { size: 12, bold: true, color: "#FFFFFF" },
  rowHeightPx: 30,
});

const headers = [
  "模块ID",
  "阶段",
  "能力类型",
  "模块名称",
  "模块定位 / 一句话说明",
  "适用课型 / 场景",
  "教学目标",
  "教师操作",
  "学生任务 / 产出",
  "AI 支持点",
  "推荐资源类型",
  "建议时长",
  "难度",
  "复用粒度",
  "优先级",
  "状态",
  "备注 / 待补充",
];

main.getRange("A8:Q8").values = [headers];
fmt(main.getRange("A8:Q8"), {
  fill: colors.brand700,
  font: { bold: true, color: "#FFFFFF", size: 10 },
  horizontalAlignment: "center",
  rowHeightPx: 34,
});

const emptyRows = Array.from({ length: 120 }, () => Array(headers.length).fill(null));
main.getRange("A9:Q128").values = emptyRows;
fmt(main.getRange("A9:Q128"), {
  fill: colors.surface,
  font: { size: 10, color: colors.textPrimary },
  wrapText: true,
  rowHeightPx: 28,
});

for (let row = 10; row <= 128; row += 2) {
  main.getRange(`A${row}:Q${row}`).format.fill = "#FBFCFF";
}

const table = main.tables.add("A8:Q128", true, "ModuleLibraryTable");
table.showFilterButton = true;
try {
  table.style = "TableStyleMedium2";
} catch {
  // Keep the manual visual system styling if the host ignores table styles.
}

addListValidation(main, "B9:B128", ["课前", "课中", "课后"]);
addListValidation(main, "C9:C128", ["听力", "口语", "阅读", "写作", "综合能力"]);
addListValidation(main, "K9:K128", ["文本", "音频", "视频", "图片", "案例", "练习", "测评", "数据 / 证据", "无"]);
addListValidation(main, "L9:L128", ["5分钟以内", "5-10分钟", "10-20分钟", "20分钟以上", "可变"]);
addListValidation(main, "M9:M128", ["低", "中", "高"]);
addListValidation(main, "N9:N128", ["单课", "单元", "课程", "跨课程通用"]);
addListValidation(main, "O9:O128", ["P0", "P1", "P2", "待定"]);
addListValidation(main, "P9:P128", ["待补充", "草稿", "已确认", "待评审", "已归档"]);

addContainsFormat(main.getRange("B9:B128"), "课前", colors.brand100, colors.brand700);
addContainsFormat(main.getRange("B9:B128"), "课中", colors.amberSoft, "#9A5B00");
addContainsFormat(main.getRange("B9:B128"), "课后", colors.greenSoft, colors.green);
addContainsFormat(main.getRange("C9:C128"), "听力", colors.cyanSoft, "#0B7D91");
addContainsFormat(main.getRange("C9:C128"), "口语", colors.brand100, colors.brand700);
addContainsFormat(main.getRange("C9:C128"), "阅读", colors.surfaceAlt, colors.textSecondary);
addContainsFormat(main.getRange("C9:C128"), "写作", colors.amberSoft, "#9A5B00");
addContainsFormat(main.getRange("C9:C128"), "综合能力", colors.violetSoft, colors.violet);
addContainsFormat(main.getRange("P9:P128"), "待补充", "#FFF7ED", "#B45309");
addContainsFormat(main.getRange("P9:P128"), "已确认", colors.greenSoft, colors.green);
addContainsFormat(main.getRange("P9:P128"), "待评审", colors.cyanSoft, "#0B7D91");

main.freezePanes.freezeRows(8);
main.freezePanes.freezeColumns(3);

// Matrix sheet
setWidths(matrix, [98, 170, 170, 170, 170, 190], 55);
fmt(matrix.getRange("A1:F55"), { fill: colors.page });
mergeSet(matrix, "A1:F1", "阶段 × 能力矩阵", {
  fill: colors.page,
  font: { size: 20, bold: true, color: colors.brand900 },
  rowHeightPx: 42,
});
mergeSet(matrix, "A2:F2", "用于快速把模块放进课前 / 课中 / 课后，以及听力 / 口语 / 阅读 / 写作 / 综合能力五类区域。完整字段请回到“模块库填写”页录入。", {
  fill: colors.page,
  font: { size: 10, color: colors.textSecondary },
  rowHeightPx: 32,
});
matrix.getRange("A4:F4").values = [["阶段 / 能力", "听力", "口语", "阅读", "写作", "综合能力"]];
fmt(matrix.getRange("A4:F4"), {
  fill: colors.brand700,
  font: { bold: true, color: "#FFFFFF", size: 10 },
  horizontalAlignment: "center",
  rowHeightPx: 30,
});

const matrixBlocks = [
  { label: "课前", start: 5, end: 16, fill: colors.brand100, accent: colors.brand700 },
  { label: "课中", start: 18, end: 29, fill: colors.amberSoft, accent: "#9A5B00" },
  { label: "课后", start: 31, end: 42, fill: colors.greenSoft, accent: colors.green },
];

for (const block of matrixBlocks) {
  mergeSet(matrix, `A${block.start}:A${block.end}`, block.label, {
    fill: block.fill,
    font: { size: 16, bold: true, color: block.accent },
    horizontalAlignment: "center",
  });
  fmt(matrix.getRange(`B${block.start}:F${block.end}`), {
    fill: colors.surface,
    font: { size: 10, color: colors.textPrimary },
    rowHeightPx: 26,
  });
}

mergeSet(matrix, "A45:F45", "填写提醒", {
  fill: colors.brand900,
  font: { size: 12, bold: true, color: "#FFFFFF" },
  rowHeightPx: 28,
});
mergeSet(matrix, "A46:F48", "矩阵页适合先做头脑风暴和快速归位；进入正式模块库时，请在“模块库填写”页补齐模块ID、定位、教学目标、教师操作、学生产出、AI支持点和状态。", {
  fill: colors.surface,
  font: { size: 10, color: colors.textSecondary },
});
matrix.freezePanes.freezeRows(4);

// Guide sheet
setWidths(guide, [160, 160, 160, 160, 160, 160, 220], 80);
fmt(guide.getRange("A1:G80"), { fill: colors.page });
mergeSet(guide, "A1:G1", "填写说明与选项", {
  fill: colors.page,
  font: { size: 20, bold: true, color: colors.brand900 },
  rowHeightPx: 42,
});
mergeSet(guide, "A2:G2", "本页用于统一产品组填写口径。下拉选项已同步到主填写表，尽量不要临时新建分类。", {
  fill: colors.page,
  font: { size: 10, color: colors.textSecondary },
  rowHeightPx: 30,
});

mergeSet(guide, "A4:G4", "推荐填写流程", {
  fill: colors.brand900,
  font: { bold: true, color: "#FFFFFF", size: 12 },
  rowHeightPx: 28,
});
guide.getRange("A5:G8").values = [
  ["1", "先在“阶段能力矩阵”中快速归位模块", "", "", "", "", ""],
  ["2", "回到“模块库填写”页补齐模块名称、定位、目标、教师操作、学生产出", "", "", "", "", ""],
  ["3", "选择阶段、能力类型、资源类型、难度、复用粒度、优先级和状态", "", "", "", "", ""],
  ["4", "产品评审后将状态从“待补充/草稿”推进到“已确认/已归档”", "", "", "", "", ""],
];
for (let row = 5; row <= 8; row++) {
  mergeSet(guide, `B${row}:G${row}`, guide.getRange(`B${row}`).values[0][0], {
    fill: colors.surface,
    font: { size: 10, color: colors.textPrimary },
  });
  fmt(guide.getRange(`A${row}:A${row}`), {
    fill: colors.brand100,
    font: { bold: true, color: colors.brand700 },
    horizontalAlignment: "center",
  });
}

const optionHeaders = ["阶段", "能力类型", "推荐资源类型", "建议时长", "难度", "复用粒度", "状态"];
const optionRows = [
  ["课前", "听力", "文本", "5分钟以内", "低", "单课", "待补充"],
  ["课中", "口语", "音频", "5-10分钟", "中", "单元", "草稿"],
  ["课后", "阅读", "视频", "10-20分钟", "高", "课程", "已确认"],
  ["", "写作", "图片", "20分钟以上", "", "跨课程通用", "待评审"],
  ["", "综合能力", "案例", "可变", "", "", "已归档"],
  ["", "", "练习", "", "", "", ""],
  ["", "", "测评", "", "", "", ""],
  ["", "", "数据 / 证据", "", "", "", ""],
  ["", "", "无", "", "", "", ""],
];
guide.getRange("A11:G11").values = [optionHeaders];
fmt(guide.getRange("A11:G11"), {
  fill: colors.brand700,
  font: { bold: true, color: "#FFFFFF", size: 10 },
  horizontalAlignment: "center",
  rowHeightPx: 30,
});
guide.getRange("A12:G20").values = optionRows;
fmt(guide.getRange("A12:G20"), {
  fill: colors.surface,
  font: { size: 10, color: colors.textPrimary },
  rowHeightPx: 24,
});

mergeSet(guide, "A23:G23", "视觉系统落地说明", {
  fill: colors.brand900,
  font: { bold: true, color: "#FFFFFF", size: 12 },
  rowHeightPx: 28,
});
guide.getRange("A24:G32").values = [
  ["主色", "Platform Blue", colors.brand600, "用于标题、主表头、核心流程节点", "", "", ""],
  ["辅助色", "AI Cyan", colors.cyan, "用于 AI 支持点、智能提示、待评审状态", "", "", ""],
  ["辅助色", "Edu Green", colors.green, "用于课后、完成、已确认", "", "", ""],
  ["辅助色", "Insight Amber", colors.amber, "用于课中、提醒、进行中", "", "", ""],
  ["辅助色", "Accent Violet", colors.violet, "仅用于综合能力等少量维度区分", "", "", ""],
  ["底色", "Surface Page", colors.page, "浅底控制台风格", "", "", ""],
  ["容器", "Surface Card", colors.surface, "白卡 + 浅边界，不做深色大屏", "", "", ""],
  ["文字", "Text Primary", colors.textPrimary, "高信息密度下保持清晰可读", "", "", ""],
  ["边框", "Border Default", colors.border, "弱化网格感，突出结构分区", "", "", ""],
];
fmt(guide.getRange("A24:G32"), {
  fill: colors.surface,
  font: { size: 10, color: colors.textPrimary },
  rowHeightPx: 30,
});
for (let row = 24; row <= 32; row++) {
  const description = guide.getRange(`D${row}`).values[0][0];
  guide.getRange(`C${row}:C${row}`).format.fill = guide.getRange(`C${row}`).values[0][0];
  guide.getRange(`C${row}:C${row}`).values = [[""]];
  mergeSet(guide, `D${row}:G${row}`, description, {
    fill: colors.surface,
    font: { size: 10, color: colors.textPrimary },
  });
}
guide.freezePanes.freezeRows(11);

const inspections = [];
inspections.push(await workbook.inspect({
  kind: "table",
  range: "模块库填写!A1:Q15",
  include: "values,formulas",
  tableMaxRows: 16,
  tableMaxCols: 17,
  maxChars: 6000,
}));
inspections.push(await workbook.inspect({
  kind: "match",
  searchTerm: "#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A",
  options: { useRegex: true, maxResults: 50 },
  summary: "final formula error scan",
  maxChars: 2000,
}));

for (const [sheetName, filename] of [
  ["模块库填写", "preview-main.png"],
  ["阶段能力矩阵", "preview-matrix.png"],
  ["填写说明&选项", "preview-guide.png"],
]) {
  const preview = await workbook.render({
    sheetName,
    autoCrop: "all",
    scale: 1,
    format: "png",
  });
  await fs.writeFile(path.join(__dirname, filename), new Uint8Array(await preview.arrayBuffer()));
}

await fs.mkdir(__dirname, { recursive: true });
const output = await SpreadsheetFile.exportXlsx(workbook);
await output.save(outputPath);

console.log(JSON.stringify({
  outputPath,
  inspections: inspections.map((inspection) => inspection.ndjson.slice(0, 1000)),
}, null, 2));
