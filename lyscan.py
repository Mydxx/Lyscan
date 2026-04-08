import requests
import threading
import queue
import time
import argparse
import json
from urllib.parse import urlparse
from colorama import Fore, Style, init

init(autoreset=True)

# 内置高级字典，包含更有用的目录和文件
DEFAULT_WORDLIST = [
    # 常用目录
    'admin', 'administrator', 'backup', 'bin', 'config', 'css', 'data', 'db', 'docs', 'download', 'files', 
    'images', 'includes', 'js', 'lib', 'logs', 'media', 'public', 'static', 'temp', 'templates', 'upload', 'uploads',
    # 常用文件
    'index.html', 'index.php', 'robots.txt', 'sitemap.xml', 'README.md', 'README.txt', 'LICENSE', 'package.json', 
    'composer.json', '.gitignore', '.htaccess', 'web.config',
    # 管理面板
    'admin', 'admin.php', 'admin/index.php', 'admin/login.php', 'admin/panel.php', 'admin/dashboard', 'admin/console',
    'admincp', 'adminpanel', 'cp', 'control', 'controlpanel', 'dashboard', 'panel', 'manage', 'management',
    # 配置文件
    'config.php', 'settings.php', 'config.json', '.env', 'environment', 'appsettings.json', 'web.config',
    # 数据库文件
    'db.sql', 'database.sql', 'dump.sql', 'backup.sql', 'mysql.sql', 'postgresql.sql',
    # 日志文件
    'access.log', 'error.log', 'logs.txt', 'application.log', 'server.log',
    # 备份文件
    'backup.zip', 'backup.tar.gz', 'backup.sql', 'backup.rar', 'sitebackup.zip',
    # API 端点
    'api', 'api/v1', 'api/v2', 'api/doc', 'api/docs', 'swagger', 'swagger.json', 'openapi.json',
    # 测试文件
    'test', 'tests', 'test.php', 'tests.php', 'phpunit.xml', 'testcase',
    # 开发文件
    'dev', 'development', 'staging', 'beta', 'alpha',
    # 安全文件
    'security', 'security.txt', '.htpasswd', 'htpasswd', 'login', 'logout', 'register', 'auth',
    # 其他常见路径
    'about', 'contact', 'profile', 'user', 'users', 'account', 'accounts', 'cart', 'checkout', 'order', 'orders',
    'product', 'products', 'category', 'categories', 'search', 'results', 'faq', 'help', 'support',
    # 敏感目录
    '.git', '.svn', '.hg', 'CVS', 'backup', 'old', 'archive', 'restore',
    # 服务器文件
    'server-status', 'server-info', 'phpinfo.php', 'info.php', 'status.php',
    # CMS 特定路径
    'wp-admin', 'wp-login.php', 'wp-content', 'wp-includes', 'joomla/administrator', 'drupal/admin', 'typo3',
    # 框架特定路径
    'laravel', 'symfony', 'django', 'flask', 'rails', 'express', 'angular', 'react', 'vue',
    # 常见错误页面
    '404.html', '500.html', 'error.html', 'exception.html',
    # 其他有用路径
    'sitemap', 'sitemap.xml', 'rss', 'feed', 'atom', 'opml', 'manifest.json', 'service-worker.js'
]

class Lyscan:
    def __init__(self, url, wordlist=None, threads=10, timeout=3, user_agent=None, headers=None, proxy=None, extensions=None, silent=False, quick=False):
        self.url = url.rstrip('/')
        self.wordlist = wordlist
        self.threads = threads
        self.timeout = timeout
        self.user_agent = user_agent or "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        self.headers = headers or {}
        self.headers['User-Agent'] = self.user_agent
        self.proxy = proxy
        self.extensions = extensions or []
        self.silent = silent
        self.quick = quick
        self.queue = queue.Queue()
        self.results = []
        self.lock = threading.Lock()
        self.start_time = None
        self.total_scanned = 0
        self.total_found = 0
    def load_wordlist(self):
        if self.wordlist:
            try:
                with open(self.wordlist, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith('#'):
                            if self.extensions:
                                for ext in self.extensions:
                                    if ext.startswith('.'):
                                        self.queue.put(f"{line}{ext}")
                                    else:
                                        self.queue.put(f"{line}.{ext}")
                            else:
                                self.queue.put(line)
            except Exception as e:
                print(f"{Fore.RED}Error loading wordlist: {e}{Style.RESET_ALL}")
                exit(1)
        else:
            # 使用内置字典
            if self.quick:
                # 快速模式：只扫描最常用的路径
                quick_wordlist = [
                    'admin', 'administrator', 'backup', 'config', 'robots.txt', 'sitemap.xml', 
                    'index.php', 'index.html', '.htaccess', 'wp-admin', 'wp-login.php'
                ]
                for line in quick_wordlist:
                    if self.extensions:
                        for ext in self.extensions:
                            if ext.startswith('.'):
                                self.queue.put(f"{line}{ext}")
                            else:
                                self.queue.put(f"{line}.{ext}")
                    else:
                        self.queue.put(line)
            else:
                # 完整模式：使用所有内置字典
                for line in DEFAULT_WORDLIST:
                    if self.extensions:
                        for ext in self.extensions:
                            if ext.startswith('.'):
                                self.queue.put(f"{line}{ext}")
                            else:
                                self.queue.put(f"{line}.{ext}")
                    else:
                        self.queue.put(line)
    def scan(self):
        def worker():
            while not self.queue.empty():
                path = self.queue.get()
                try:
                    target_url = f"{self.url}/{path}"
                    proxies = {"http": self.proxy, "https": self.proxy} if self.proxy else None
                    response = requests.get(target_url, headers=self.headers, timeout=self.timeout, proxies=proxies, allow_redirects=False)
                    with self.lock:
                        self.total_scanned += 1
                    if response.status_code in [200, 301, 302, 401, 403]:
                        with self.lock:
                            self.results.append((target_url, response.status_code, len(response.content)))
                            self.total_found += 1
                            if not self.silent:
                                status_color = Fore.GREEN if response.status_code == 200 else Fore.YELLOW if response.status_code in [301, 302] else Fore.RED
                                print(f"{status_color}[{response.status_code}] {target_url} (Size: {len(response.content)} bytes){Style.RESET_ALL}")
                except Exception as e:
                    pass
                finally:
                    self.queue.task_done()
        self.start_time = time.time()
        self.load_wordlist()
        total_items = self.queue.qsize()
        if not self.silent:
            print(f"{Fore.CYAN}Starting scan with {self.threads} threads...{Style.RESET_ALL}")
            print(f"{Fore.CYAN}Target: {self.url}{Style.RESET_ALL}")
            print(f"{Fore.CYAN}Wordlist: {'Built-in' if not self.wordlist else self.wordlist}{Style.RESET_ALL}")
            print(f"{Fore.CYAN}Mode: {'Quick' if self.quick else 'Full'}{Style.RESET_ALL}")
            print(f"{Fore.CYAN}Extensions: {', '.join(self.extensions) if self.extensions else 'None'}{Style.RESET_ALL}")
            print(f"{Fore.CYAN}Total paths to scan: {total_items}{Style.RESET_ALL}")
        threads = []
        for _ in range(self.threads):
            t = threading.Thread(target=worker)
            t.daemon = True
            t.start()
            threads.append(t)
        # 显示进度
        if not self.silent:
            while any(t.is_alive() for t in threads):
                time.sleep(1)
                scanned = self.total_scanned
                found = self.total_found
                if total_items > 0:
                    progress = (scanned / total_items) * 100
                    print(f"{Fore.BLUE}\rProgress: {progress:.1f}% | Scanned: {scanned}/{total_items} | Found: {found}", end="")
            print()
        for t in threads:
            t.join()
        self.queue.join()
    def print_summary(self):
        if not self.silent:
            print(f"\n{Fore.CYAN}Scan completed in {time.time() - self.start_time:.2f} seconds{Style.RESET_ALL}")
            print(f"{Fore.CYAN}Scanned {self.total_scanned} paths, found {self.total_found} results{Style.RESET_ALL}")
            if self.results:
                print(f"\n{Fore.CYAN}Top Results (sorted by importance):{Style.RESET_ALL}")
                # 按状态码和路径重要性排序
                def sort_key(item):
                    url, status, size = item
                    # 状态码优先级：200 > 401 > 403 > 301 > 302
                    status_priority = {200: 0, 401: 1, 403: 2, 301: 3, 302: 4}
                    # 路径重要性评分
                    important_paths = ['admin', 'login', 'config', 'backup', 'database', 'api', '.git', '.htaccess']
                    path_score = sum(1 for imp in important_paths if imp in url.lower())
                    return (status_priority.get(status, 999), -path_score, url)
                sorted_results = sorted(self.results, key=sort_key)
                # 只显示前20个结果
                for url, status, size in sorted_results[:20]:
                    status_color = Fore.GREEN if status == 200 else Fore.YELLOW if status in [301, 302] else Fore.RED
                    print(f"{status_color}[{status}] {url} (Size: {size} bytes){Style.RESET_ALL}")
                if len(sorted_results) > 20:
                    print(f"{Fore.CYAN}... and {len(sorted_results) - 20} more results{Style.RESET_ALL}")
    def export_results(self, output_file):
        try:
            # 按状态码和路径重要性排序结果
            def sort_key(item):
                url, status, size = item
                status_priority = {200: 0, 401: 1, 403: 2, 301: 3, 302: 4}
                return (status_priority.get(status, 999), url)
            sorted_results = sorted(self.results, key=sort_key)
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(sorted_results, f, indent=2)
            if not self.silent:
                print(f"{Fore.CYAN}Results exported to {output_file}{Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.RED}Error exporting results: {e}{Style.RESET_ALL}")
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Lyscan - Advanced Directory Scanner")
    parser.add_argument('url', help="Target URL")
    parser.add_argument('-w', '--wordlist', help="Wordlist file (default: Built-in advanced wordlist)")
    parser.add_argument('-t', '--threads', type=int, default=10, help="Number of threads (default: 10)")
    parser.add_argument('-T', '--timeout', type=int, default=3, help="Request timeout in seconds (default: 3)")
    parser.add_argument('-ua', '--user-agent', help="Custom user agent")
    parser.add_argument('-H', '--header', action='append', help="Custom headers (e.g., -H 'X-Forwarded-For: 127.0.0.1')")
    parser.add_argument('-p', '--proxy', help="Proxy server (e.g., http://127.0.0.1:8080)")
    parser.add_argument('-e', '--extensions', help="File extensions to scan (e.g., php,html,txt)")
    parser.add_argument('-s', '--silent', action='store_true', help="Silent mode")
    parser.add_argument('-o', '--output', help="Output file to save results")
    parser.add_argument('-q', '--quick', action='store_true', help="Quick mode - scan only the most common paths")
    args = parser.parse_args()
    headers = {}
    if args.header:
        for h in args.header:
            if ':' in h:
                key, value = h.split(':', 1)
                headers[key.strip()] = value.strip()
    extensions = args.extensions.split(',') if args.extensions else []
    scanner = Lyscan(
        url=args.url,
        wordlist=args.wordlist,
        threads=args.threads,
        timeout=args.timeout,
        user_agent=args.user_agent,
        headers=headers,
        proxy=args.proxy,
        extensions=extensions,
        silent=args.silent,
        quick=args.quick
    )
    scanner.scan()
    scanner.print_summary()
    if args.output:
        scanner.export_results(args.output)