import ipaddress
from pathlib import Path

SRC = Path("ipv4_source.txt")
DST = Path("/tmp/ipv4_full.txt")
GAP_REGION = "0"

segments = []
for raw in SRC.read_text(encoding="utf-8-sig").splitlines():
    line = raw.strip()
    if not line or line.startswith("#"):
        continue
    parts = line.split("|", 2)
    if len(parts) < 3:
        raise ValueError(f"格式错误: {line}")
    sip = int(ipaddress.IPv4Address(parts[0].strip()))
    eip = int(ipaddress.IPv4Address(parts[1].strip()))
    if sip > eip:
        raise ValueError(f"起始IP大于结束IP: {line}")
    segments.append((sip, eip, parts[2].strip()))

segments.sort(key=lambda x: x[0])

filled = []
for i, (sip, eip, region) in enumerate(segments):
    if i > 0:
        prev_eip = segments[i - 1][1]
        if sip <= prev_eip:
            raise ValueError(f"存在重叠或乱序 IP 段: 第 {i + 1} 行")
        if sip > prev_eip + 1:
            filled.append((prev_eip + 1, sip - 1, GAP_REGION))
    filled.append((sip, eip, region))

lines = [
    f"{ipaddress.IPv4Address(s)}|{ipaddress.IPv4Address(e)}|{r}"
    for s, e, r in filled
]
DST.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"相邻接通完成：原始 {len(segments)} 段 -> 输出 {len(filled)} 段 -> {DST}")
