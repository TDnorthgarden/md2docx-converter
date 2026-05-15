# md2docx-converter 需求文档

## 1. 项目背景与目标

**项目名称**：md2docx-converter

**核心目标**：开发一个能够将标准 Markdown 文件无损转换为 Word (.docx) 文档的本地工具/脚本。

**技术栈**：Rust（建议使用 pulldown-cmark 解析 Markdown，docx-rs 生成 Word 文档）

---

## 2. 核心功能需求 (Functional Requirements)

### 2.1 命令行接口 (CLI)

- **基本调用**：`md2docx input.md [output.docx]`
  - 第一个参数为输入文件路径
  - 第二个参数为可选的输出文件路径，默认保存在源文件同目录下，文件名相同但扩展名为 `.docx`
- **批量转换**：`md2docx --batch <目录路径>`
  - 递归扫描目录下所有 `.md` 或 `.markdown` 文件并转换
- **选项参数**：
  - `--output, -o`：指定输出文件路径
  - `--template, -t`：指定 Word 模板文件
  - `--config, -c`：指定配置文件路径
  - `--verbose, -v`：显示详细转换信息
  - `--version, -V`：显示版本信息
  - `--help, -h`：显示帮助信息

### 2.2 文件输入与输出

- 支持读取本地 `.md` 或 `.markdown` 文件
- 支持指定输出 `.docx` 文件的保存路径，默认保存在源文件同目录下
- 支持 UTF-8、GBK、GB2312 编码自动检测与转换

### 2.3 基础语法映射（必须支持）

| Markdown 语法 | Word 样式 |
|---------------|-----------|
| `# ` ~ `###### ` | 标题 1 到标题 6 |
| `**text**` | 加粗 |
| `*text*` 或 `_text_` | 斜体 |
| `~~text~~` | 删除线 |
| `***text***` | 加粗 + 斜体 |
| 空行分隔 | 段落间距 |
| 行尾两个空格 | 软换行 |
| `- ` 或 `* ` | 无序列表 |
| `1. ` | 有序列表 |
| 多级缩进（2或4空格） | 嵌套列表 |
| `[text](url)` | 可点击超链接 |
| `![alt](src)` | 嵌入图片 |

### 2.4 扩展语法支持（进阶）

- **脚注（Footnotes）**：
  - 语法：`文本[^1]` + `[^1]: 脚注内容`
  - 转换为 Word 脚注格式，自动编号

- **任务列表（Task Lists）**：
  - 语法：`- [ ] 未完成` / `- [x] 已完成`
  - 转换为带复选框符号的列表项

- **定义列表（Definition Lists）**：
  - 语法：
    ```
    术语
    : 定义内容
    ```
  - 转换为缩进的术语-定义格式

- **数学公式（Math/LaTeX）**（可选）：
  - 行内公式：`$E=mc^2$`
  - 块级公式：`$$\sum_{i=1}^n x_i$$`
  - 转换为 Word 公式对象或图片

- **目录生成（TOC）**（可选）：
  - 识别 `[TOC]` 或 `<!-- TOC -->` 标记
  - 自动生成基于标题层级的目录

- **警告框/提示框（Callouts）**：
  - 语法：`> [!NOTE]`、`> [!WARNING]`、`> [!TIP]`、`> [!IMPORTANT]`
  - 转换为带样式的文本框或缩进段落

### 2.5 复杂元素处理

#### 2.5.1 表格

- 解析 Markdown 表格（含表头、分隔行、内容行）
- 支持对齐方式：`:---` 左对齐、`:---:` 居中、`---:` 右对齐
- 生成 Word 表格，保留行列结构
- 表格跨页时自动重复表头
- 支持基本的表格样式配置

#### 2.5.2 代码块

- 行内代码：使用等宽字体（如 Consolas、Courier New）
- 块级代码：识别围栏代码块 ` ``` ` 和缩进代码块
- 可选：根据语言标识应用语法高亮样式
- 代码块背景色和边框样式可配置

#### 2.5.3 图片处理

- 支持本地图片（相对路径和绝对路径）
- 支持网络图片 URL（可选功能，需联网下载）
- 图片尺寸控制：支持 `![img](url =100x200)` 或 `![img](url){width=100 height=200}` 语法
- 大图片自动缩放以适配页面宽度
- 图片对齐方式处理（默认居中）
- 图片缺失时的占位符处理

#### 2.5.4 引用块

- 解析 `>` 开头的引用块
- 支持多级嵌套引用
- 转换为 Word 引用样式（缩进 + 左边框）

### 2.6 元数据处理 (Front Matter)

- 解析 YAML Front Matter（`---` 包裹的头部元数据）
- 映射字段：
  - `title` → 文档标题
  - `author` → 文档作者
  - `date` → 创建日期
  - `tags` → 文档标签（可选）
- 可选：根据元数据自动生成封面页
- 元数据写入 Word 文档属性

---

## 3. 样式与定制化需求

### 3.1 全局样式

- **默认字体设置**：
  - 中文：宋体 / 微软雅黑
  - 英文：Arial / Calibri
  - 代码：Consolas / Courier New
- **正文字号**：12pt（小四号）
- **行间距**：1.5 倍行距（可配置）
- **页边距**：上下 2.54cm，左右 3.17cm（Word 默认）

### 3.2 样式映射

- 每个 Markdown 元素类型可独立配置 Word 样式
- 支持自定义样式名称映射
- 样式配置示例：
  ```yaml
  styles:
    heading1: "标题 1"
    heading2: "标题 2"
    body: "正文"
    code: "代码"
    quote: "引用"
  ```

### 3.3 模板支持（可选高阶需求）

- 允许用户提供一个 `.docx` 模板文件
- 转换时自动套用模板中的标题、正文等样式
- 类似 Pandoc 的 `--reference-doc` 机制
- 模板中的页眉页脚保留

---

## 4. 配置需求

### 4.1 配置文件

- **项目级配置**：`.md2docx.yaml` 或 `.md2docx.json`（位于项目根目录）
- **用户级全局配置**：`~/.config/md2docx/config.yaml`
- **命令行参数** > **项目级配置** > **用户级全局配置** > **默认值**

### 4.2 配置项示例

```yaml
# 编码设置
encoding:
  default: "utf-8"
  fallback: ["gbk", "gb2312"]

# 字体设置
fonts:
  chinese: "宋体"
  english: "Arial"
  code: "Consolas"

# 样式设置
styles:
  font_size: 12
  line_spacing: 1.5
  paragraph_spacing: 8

# 图片设置
images:
  max_width: 600
  auto_resize: true
  download_remote: false

# 输出设置
output:
  default_extension: ".docx"
  overwrite: false
```

---

## 5. 非功能性需求

### 5.1 编码兼容

- 必须完美支持 UTF-8 编码
- 自动检测文件编码（UTF-8、GBK、GB2312、ISO-8859-1 等）
- 确保转换中文、特殊符号时不会出现乱码

### 5.2 错误处理

- **文件级错误**：
  - 文件不存在：给出明确提示，检查路径拼写
  - 权限不足：提示用户检查文件权限
  - 编码无法识别：提示可能的编码并建议转换
- **语法级警告**：
  - 遇到无法识别的语法时给出警告而非静默忽略
  - 警告包含行号和列号信息
  - `--strict` 模式下可将警告视为错误
- **部分转换**：
  - 即使有错误也尽量完成转换
  - 转换完成后输出问题汇总报告
  - 报告格式：`[WARNING] line 42: Unsupported syntax`

### 5.3 性能要求

- 对于常规大小（1MB 以内）的文档，转换时间应控制在 3 秒内
- 内存使用：处理大文件时应流式处理，避免一次性加载全部内容
- 支持 10MB 以上的文档转换（可能需要更多时间）

### 5.4 兼容性

- 生成的 Word 文档应兼容：
  - Microsoft Word 2016 及以上版本
  - WPS Office
  - LibreOffice Writer
  - macOS Pages
- 使用标准的 OOXML 格式，避免私有扩展

### 5.5 可测试性

- 提供标准测试用例集
- 支持单元测试和集成测试
- 提供回归测试机制

---

## 6. 项目结构建议

```
md2docx-converter/
├── src/
│   ├── main.rs           # CLI 入口
│   ├── lib.rs            # 核心库
│   ├── parser/
│   │   ├── mod.rs
│   │   ├── markdown.rs   # Markdown 解析器
│   │   └── frontmatter.rs # Front Matter 解析
│   ├── converter/
│   │   ├── mod.rs
│   │   ├── docx.rs       # Word 文档生成
│   │   └── styles.rs     # 样式处理
│   ├── config/
│   │   └── mod.rs        # 配置管理
│   └── error.rs          # 错误类型定义
├── tests/
│   ├── fixtures/         # 测试用例
│   └── integration/
├── templates/            # 模板文件
├── Cargo.toml
└── README.md
```

---

## 7. 依赖建议

```toml
[dependencies]
pulldown-cmark = "0.9"    # Markdown 解析
docx-rs = "0.4"           # Word 文档生成
serde = { version = "1.0", features = ["derive"] }
serde_yaml = "0.9"        # YAML 配置解析
clap = { version = "4.0", features = ["derive"] }  # CLI 参数解析
anyhow = "1.0"            # 错误处理
tracing = "0.1"           # 日志
chardet = "0.2"           # 编码检测
reqwest = { version = "0.11", features = ["blocking"] }  # 网络图片下载（可选）
```

---

## 8. 版本规划

### v0.1.0 - MVP（最小可行产品）
- 基础 Markdown 语法转换
- CLI 基本调用
- 中文支持

### v0.2.0 - 功能完善
- 表格支持
- 代码块样式
- 配置文件支持

### v0.3.0 - 高级功能
- 模板支持
- Front Matter 解析
- 批量转换

### v1.0.0 - 正式发布
- 完整的扩展语法支持
- 性能优化
- 完善的文档和测试
