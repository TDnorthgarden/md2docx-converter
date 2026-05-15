# md2docx-converter

将 Markdown 文件转换为 Word 文档的工具。

## 功能特性

- 支持标准 Markdown 语法
- 支持中文、英文混合文档
- 支持表格、代码块、列表
- 支持配置自定义字体和样式
- 支持命令行和 Docker 两种使用方式

## 安装

### 方式一：系统包安装（推荐）

```bash
# 安装依赖
sudo apt-get install -y python3-docx python3-click python3-yaml python3-markdown python3-chardet

# 安装本项目
sudo cp -r src/md2docx /usr/lib/python3/dist-packages/
sudo cp bin/md2docx /usr/local/bin/
```

### 方式二：Docker

```bash
docker build -t md2docx .
```

## 使用方法

### 命令行

```bash
# 基本用法
md2docx input.md

# 指定输出文件
md2docx input.md output.docx

# 使用 -o 选项
md2docx input.md -o output.docx

# 显示详细信息
md2docx input.md -v

# 使用自定义配置
md2docx input.md -c config.yaml
```

### Docker

```bash
# 将文档放在 docs 目录
mkdir -p docs
cp your-file.md docs/

# 运行转换
docker run --rm -v $(pwd)/docs:/docs md2docx /docs/your-file.md /docs/output.docx
```

### Python API

```python
from md2docx import convert_file, convert_string

# 转换文件
convert_file("input.md", "output.docx")

# 转换字符串
doc = convert_string("# Hello\n\nWorld")
doc.save("output.docx")
```

## 配置

创建 `.md2docx.yaml` 配置文件：

```yaml
fonts:
  chinese: "宋体"
  english: "Arial"
  code: "Consolas"

styles:
  font_size: 12
  line_spacing: 1.5
  paragraph_spacing: 8

images:
  max_width: 600
  auto_resize: true
```

## 支持的 Markdown 语法

### 基础语法
- 标题（# ~ ######）
- **加粗**、*斜体*、***粗斜体***
- ~~删除线~~
- `行内代码`
- [链接](url)
- ![图片](url)

### 列表
- 无序列表（- 或 *）
- 有序列表（1. 2. 3.）
- 嵌套列表

### 复杂元素
- 表格
- 代码块（```）
- 引用块（>）
- 分隔线（---）

## 项目结构

```
md2docx-converter/
├── src/
│   └── md2docx/
│       ├── __init__.py      # 包入口
│       ├── cli.py           # 命令行接口
│       ├── config.py        # 配置管理
│       ├── converter.py     # 文档转换器
│       └── parser.py        # Markdown 解析器
├── tests/
│   ├── fixtures/            # 测试用例
│   └── test_converter.py    # 单元测试
├── Dockerfile               # Docker 镜像
├── Makefile                 # 构建脚本
└── pyproject.toml           # 项目配置
```

## 开发

```bash
# 运行测试
make test

# 构建 Docker 镜像
make docker

# 清理生成文件
make clean
```

## 版本历史

### v0.1.0 (2026-05-14)
- 初始版本
- 支持基础 Markdown 语法转换
- 支持中文文档
- 命令行接口
- Docker 支持

## 许可证

MIT License
