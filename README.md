# ip2region (IPv4 xdb 自动构建)

基于 `ip2region` Python xdb v2.0 生成器，用于维护自定义 IPv4 归属地数据并自动构建二进制数据库文件 `ip2region_v4.xda`。

## 目录说明

- `ipv4_source.txt`：IPv4 源数据文件，每行格式为 `start_ip|end_ip|region`（支持 `#` 注释与空行）。
- `fill_gaps.py`：校验源数据格式、检查网段重叠，并将相邻网段之间的未覆盖区间以 `0` 补全。
- `[invalid URL]` & `xdb/`：xdb v2.0 二进制数据库生成入口与核心实现（默认采用 `VectorIndex` 策略）。
- `.github/workflows/build-xdb.yml`：GitHub Actions 工作流，当 `ipv4_source.txt` 更新推送或手动触发时，自动生成并提交 `ip2region_v4.xda` 到仓库根目录。
- `ip2region_v4.xda`：自动构建生成的最终二进制数据库文件。

## 本地使用

1. 校验并补全 IPv4 源数据：
   ```bash
   python fill_gaps.py
   # 或指定路径：python fill_gaps.py --src ipv4_source.txt --dst /tmp/ipv4_full.txt
   ```

2. 生成二进制数据库文件：
   ```bash
   python [invalid URL] gen --src=/tmp/ipv4_full.txt --dst=./ip2region_v4.xda
   ```
