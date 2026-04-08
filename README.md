# Lyscan - 高级目录扫描工具

Lyscan是一款功能强大的目录扫描工具，专为安全测试和渗透测试人员设计，比传统的dirsearch等工具更高效、更灵活。

## 功能特性

- **多线程扫描**：支持自定义线程数，提高扫描速度
- **内置高级字典**：包含常用目录、管理面板、配置文件、API端点等多种有用路径
- **快速模式**：快速扫描最常用的路径，节省时间
- **自定义字典**：支持使用自定义字典文件
- **文件扩展名扫描**：可以指定要扫描的文件扩展名
- **自定义请求头**：支持添加自定义HTTP请求头
- **代理支持**：可以通过代理服务器进行扫描
- **超时设置**：可自定义请求超时时间
- **静默模式**：支持静默扫描，只输出结果
- **结果导出**：支持将扫描结果导出为JSON格式
- **彩色输出**：使用彩色输出，提高结果可读性
- **实时进度显示**：显示扫描进度、已扫描路径数和发现结果数
- **智能结果排序**：按状态码和路径重要性排序，优先显示最有用的结果

## 安装依赖

```bash
pip install requests colorama
```

## 使用方法

### 基本用法

```bash
python lyscan.py http://example.com
```

### 高级用法

```bash
# 使用自定义字典
python lyscan.py http://example.com -w custom_wordlist.txt

# 使用多线程
python lyscan.py http://example.com -t 20

# 扫描特定文件扩展名
python lyscan.py http://example.com -e php,html,txt

# 添加自定义请求头
python lyscan.py http://example.com -H 'X-Forwarded-For: 127.0.0.1' -H 'Referer: http://example.com'

# 使用代理
python lyscan.py http://example.com -p http://127.0.0.1:8080

# 导出结果
python lyscan.py http://example.com -o results.json

# 静默模式
python lyscan.py http://example.com -s -o results.json

# 快速模式（只扫描最常用路径）
python lyscan.py http://example.com -q

# 快速模式 + 多线程 + 导出结果
python lyscan.py http://example.com -q -t 20 -o quick_results.json
```

## 命令行参数

| 参数 | 描述 | 默认值 |
|------|------|--------|
| url | 目标URL | 必需 |
| -w, --wordlist | 字典文件路径 | 内置高级字典 |
| -t, --threads | 线程数 | 10 |
| -T, --timeout | 请求超时时间(秒) | 3 |
| -ua, --user-agent | 自定义User-Agent | 默认为Chrome浏览器UA |
| -H, --header | 自定义请求头 | 无 |
| -p, --proxy | 代理服务器 | 无 |
| -e, --extensions | 文件扩展名 | 无 |
| -s, --silent | 静默模式 | False |
| -o, --output | 结果输出文件 | 无 |
| -q, --quick | 快速模式 - 只扫描最常用的路径 | False |

## 与dirsearch对比

| 特性 | Lyscan | Dirsearch |
|------|--------|-----------|
| 多线程支持 | ✅ | ✅ |
| 内置高级字典 | ✅ (包含多种有用路径) | ❌ (需要单独下载字典) |
| 快速模式 | ✅ (只扫描常用路径) | ❌ |
| 自定义字典 | ✅ | ✅ |
| 文件扩展名扫描 | ✅ | ✅ |
| 自定义请求头 | ✅ | ✅ |
| 代理支持 | ✅ | ✅ |
| 超时设置 | ✅ | ✅ |
| 静默模式 | ✅ | ✅ |
| 结果导出 | ✅ (JSON) | ✅ (多种格式) |
| 彩色输出 | ✅ | ✅ |
| 实时进度显示 | ✅ | ⚠️ (有限) |
| 智能结果排序 | ✅ (按重要性排序) | ❌ |
| 代码简洁性 | ✅ (单文件，约240行) | ❌ (多文件，复杂结构) |
| 安装便捷性 | ✅ (仅需2个依赖) | ❌ (依赖较多) |
| 运行速度 | ✅ (优化的线程管理) | ⚠️ (相对较慢) |
| 内存占用 | ✅ (低) | ⚠️ (较高) |
| 可维护性 | ✅ (代码清晰，易于扩展) | ❌ (代码结构复杂) |
| 跨平台兼容性 | ✅ (纯Python) | ✅ (纯Python) |

## 优势

1. **简洁高效**：单文件设计，代码量少，运行速度快
2. **易于安装**：依赖极少，仅需requests和colorama
3. **内置高级字典**：包含常用目录、管理面板、配置文件等多种有用路径，无需额外下载
4. **快速模式**：快速扫描最常用的路径，节省时间
5. **实时进度显示**：直观显示扫描进度，让您了解扫描状态
6. **智能结果排序**：按状态码和路径重要性排序，优先显示最有用的结果
7. **高度定制**：支持多种自定义选项，满足不同场景需求
8. **内存友好**：优化的内存使用，适合长时间扫描
9. **结果清晰**：彩色输出，结果一目了然
10. **易于扩展**：代码结构清晰，便于添加新功能

## 示例输出

### 快速模式扫描

```
Starting scan with 10 threads...
Target: http://example.com
Wordlist: Built-in
Mode: Quick
Extensions: None
Total paths to scan: 11
Progress: 100.0% | Scanned: 11/11 | Found: 3

Scan completed in 1.23 seconds
Scanned 11 paths, found 3 results

Top Results (sorted by importance):
[200] http://example.com/index.php (Size: 1234 bytes)
[403] http://example.com/admin (Size: 456 bytes)
[301] http://example.com/wp-admin (Size: 123 bytes)
```

### 完整模式扫描

```
Starting scan with 20 threads...
Target: http://example.com
Wordlist: Built-in
Mode: Full
Extensions: php,html
Total paths to scan: 200
Progress: 100.0% | Scanned: 200/200 | Found: 15

Scan completed in 5.67 seconds
Scanned 200 paths, found 15 results

Top Results (sorted by importance):
[200] http://example.com/index.php (Size: 1234 bytes)
[403] http://example.com/admin (Size: 456 bytes)
[403] http://example.com/config.php (Size: 234 bytes)
[301] http://example.com/wp-admin (Size: 123 bytes)
[200] http://example.com/robots.txt (Size: 56 bytes)
[200] http://example.com/sitemap.xml (Size: 120 bytes)
... and 9 more results
```

## 注意事项

- 请在合法授权的情况下使用本工具
- 扫描速度不宜过快，以免对目标服务器造成过大负载
- 建议使用合适的字典文件，避免无意义的请求

## 许可证

MIT License