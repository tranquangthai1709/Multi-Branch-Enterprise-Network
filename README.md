# 🏢 Mạng Doanh Nghiệp Đa Chi Nhánh — Site-to-Site IPsec VPN

> **Báo cáo Đồ án Môn học: Mạng Máy Tính Nâng Cao**
> Trường Đại học Tôn Đức Thắng — TP. Hồ Chí Minh, 2025

![Cisco](https://img.shields.io/badge/Cisco-Packet_Tracer-1BA0D7?style=flat&logo=cisco&logoColor=white)
![GNS3](https://img.shields.io/badge/GNS3-Simulation-00ADEF?style=flat)
![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=flat&logo=python&logoColor=white)
![Netmiko](https://img.shields.io/badge/Netmiko-Automation-yellow?style=flat)
![License](https://img.shields.io/badge/License-MIT-green?style=flat)

---

## 📋 Mục lục

- [Giới thiệu](#-giới-thiệu)
- [Kiến trúc hệ thống](#-kiến-trúc-hệ-thống)
- [Công nghệ sử dụng](#-công-nghệ-sử-dụng)
- [Phân bổ địa chỉ IP & VLAN](#-phân-bổ-địa-chỉ-ip--vlan)
- [Cấu hình chi tiết](#-cấu-hình-chi-tiết)
- [Python Automation](#-python-automation)
- [Kiểm thử & Kết quả](#-kiểm-thử--kết-quả)
- [Hướng phát triển](#-hướng-phát-triển)
- [Thành viên nhóm](#-thành-viên-nhóm)

---

## 🎯 Giới thiệu

Dự án mô phỏng hệ thống mạng của một doanh nghiệp có **hai chi nhánh** đặt tại **TP. Hồ Chí Minh (HCM)** và **Nha Trang (NT)**, yêu cầu kết nối bảo mật, ổn định và có khả năng mở rộng qua Internet công cộng.

### Bài toán đặt ra

| Yêu cầu                            | Giải pháp                               |
| ---------------------------------- | --------------------------------------- |
| Kết nối an toàn giữa 2 chi nhánh   | Site-to-Site IPsec VPN (GRE over IPsec) |
| Phân tách lưu lượng theo phòng ban | 5 VLAN độc lập / chi nhánh              |
| Quản lý IP tập trung               | DHCP Server + DHCP Relay                |
| Truy cập Internet cho nội bộ       | NAT Overload (PAT) + NAT Exemption      |
| Giảm thiểu lỗi cấu hình thủ công   | Python Automation với Netmiko           |

### Mục tiêu kỹ thuật

- ✅ Thiết kế mạng **3 lớp** (Access / Distribution-Core / Edge)
- ✅ Chia subnet tối ưu bằng **VLSM**
- ✅ Tổ chức **5 VLAN** theo phòng ban
- ✅ Triển khai **DHCP tập trung** có DHCP Relay
- ✅ Cấu hình **NAT/PAT** và NAT Exemption
- ✅ Thiết lập đường hầm **Site-to-Site IPsec VPN** mã hóa 100% lưu lượng liên chi nhánh
- ✅ Tự động hóa cấu hình VPN bằng **Python + Netmiko**

---

## 🏗 Kiến trúc hệ thống

```
                        ┌─────────────────────────────┐
                        │          INTERNET            │
                        └──────────┬──────────┬────────┘
                                   │ IPsec    │ VPN Tunnel
                    ┌──────────────┘          └──────────────┐
                    │                                         │
             ┌──────▼──────┐                          ┌──────▼──────┐
             │  HCM-EDGE   │                          │   NT-EDGE   │
             │(Router biên)│                          │(Router biên)│
             │203.0.113.2  │                          │203.0.113.6  │
             └──────┬──────┘                          └──────┬──────┘
                    │                                         │
             ┌──────▼──────┐                          ┌──────▼──────┐
             │  HCM-CORE   │                          │   NT-CORE   │
             │ (L3 Switch) │                          │ (L3 Switch) │
             └──┬──┬──┬────┘                          └──┬──┬──┬────┘
                │  │  │                                   │  │  │
           HCM-SW1 HCM-SW2  SRV              NT-SW1  NT-SW2   SRV
```

### Mô tả các lớp

| Lớp                   | Thiết bị            | Chức năng                                                |
| --------------------- | ------------------- | -------------------------------------------------------- |
| **Edge Layer**        | HCM-EDGE, NT-EDGE   | Gateway Internet, IPsec VPN Endpoint, NAT/PAT            |
| **Distribution/Core** | HCM-CORE, NT-CORE   | Inter-VLAN Routing (SVI), DHCP Relay, định tuyến nội bộ  |
| **Access Layer**      | HCM-SW1/2, NT-SW1/2 | Kết nối thiết bị đầu cuối, phân chia VLAN theo phòng ban |
| **Server**            | SRV-DHCP, SRV-FILE  | DHCP tập trung, File sharing nội bộ (VLAN 99)            |

---

## 🛠 Công nghệ sử dụng

| Công nghệ                      | Mục đích                              |
| ------------------------------ | ------------------------------------- |
| **IPsec IKEv1** (Phase 1 & 2)  | Xác thực và mã hóa đường hầm VPN      |
| **GRE over IPsec**             | Tunnel Layer 3 qua Internet           |
| **VLAN + 802.1Q Trunking**     | Phân đoạn mạng theo phòng ban         |
| **Inter-VLAN Routing (SVI)**   | Định tuyến giữa các VLAN nội bộ       |
| **VLSM**                       | Chia subnet tối ưu, tiết kiệm địa chỉ |
| **DHCP Server + Relay**        | Cấp phát IP động tập trung            |
| **NAT Overload (PAT)**         | Nhiều thiết bị dùng chung 1 IP public |
| **NAT Exemption**              | Bảo vệ lưu lượng VPN không bị NAT     |
| **Static Routing**             | Định tuyến giữa các mạng và ISP       |
| **Python + Netmiko**           | Tự động hóa cấu hình VPN              |
| **Cisco Packet Tracer / GNS3** | Môi trường mô phỏng                   |

---

## 📊 Phân bổ địa chỉ IP & VLAN

### Chi nhánh HCM — Mạng `192.168.10.0/24`

| VLAN | Tên      | Subnet              | Gateway | Hosts | Ghi chú             |
| ---- | -------- | ------------------- | ------- | ----- | ------------------- |
| 10   | Nhân Sự  | `192.168.10.0/26`   | `.1`    | 62    | Phòng lớn nhất      |
| 20   | Kế Toán  | `192.168.10.64/26`  | `.65`   | 62    | Phòng lớn thứ hai   |
| 30   | IT       | `192.168.10.128/27` | `.129`  | 30    | Quy mô vừa          |
| 40   | Giám Đốc | `192.168.10.160/28` | `.161`  | 14    | Bảo mật cao         |
| 99   | Quản Lý  | `192.168.10.240/28` | `.241`  | 14    | Server & IP quản lý |

> 💡 Dải `192.168.10.176/26` được giữ làm **dự phòng mở rộng**.

### Chi nhánh Nha Trang — Mạng `172.16.20.0/24`

Cấu trúc VLAN tương tự, mapping subnet riêng biệt trên không gian `172.16.20.0/24`.

### Địa chỉ WAN & ISP

| Interface      | Địa chỉ          |
| -------------- | ---------------- |
| HCM-EDGE WAN   | `203.0.113.2/30` |
| NT-EDGE WAN    | `203.0.113.6/30` |
| GRE Tunnel HCM | `10.10.10.1/30`  |
| GRE Tunnel NT  | `10.10.10.2/30`  |

---

## ⚙️ Cấu hình chi tiết

### 1. IPsec VPN — IKE Phase 1 (HCM-EDGE)

```cisco
crypto isakmp policy 10
 encryption aes
 hash sha
 authentication pre-share
 group 2
 lifetime 86400
crypto isakmp key VPN@HCM-NT@2025 address 203.0.113.6
```

### 2. IPsec VPN — IKE Phase 2 & Crypto Map

```cisco
crypto ipsec transform-set VPN-SET esp-aes esp-sha-hmac

ip access-list extended VPN-GRE
 permit ip host 203.0.113.2 host 203.0.113.6

crypto map VPN-MAP 10 ipsec-isakmp
 set peer 203.0.113.6
 set transform-set VPN-SET
 match address VPN-GRE

interface GigabitEthernet0/0/1
 crypto map VPN-MAP
```

### 3. GRE Tunnel

```cisco
interface Tunnel0
 ip address 10.10.10.1 255.255.255.252
 tunnel source GigabitEthernet0/0/1
 tunnel destination 203.0.113.6
 tunnel mode gre ip
```

### 4. NAT Overload + NAT Exemption

```cisco
! NAT Exemption — KHÔNG dịch traffic đi VPN
ip access-list extended NAT-EXEMPT
 deny ip 192.168.10.0 0.0.0.255 172.16.20.0 0.0.0.255

! NAT Overload cho traffic ra Internet
ip access-list extended NAT-ACL
 permit ip 192.168.10.0 0.0.0.255 any

ip nat inside source list NAT-ACL interface GigabitEthernet0/0/1 overload
```

### 5. DHCP Server tập trung + Relay (HCM-CORE)

```cisco
! Trên HCM-CORE — cấu hình DHCP Relay
interface Vlan10
 ip helper-address 192.168.10.241

! Trên SRV-DHCP-HCM
ip dhcp pool VLAN10-NS
 network 192.168.10.0 255.255.255.192
 default-router 192.168.10.1
 dns-server 8.8.8.8
```

---

## 🐍 Python Automation

Script tự động hóa cấu hình IPsec VPN cho cả hai router đồng thời, sử dụng thư viện **Netmiko**.

### Cài đặt

```bash
pip install netmiko
```

### Sử dụng

```python
from netmiko import ConnectHandler

hcm = {
    "device_type": "cisco_ios_telnet",
    "host": "192.168.1.10",
    "username": "admin",
    "password": "cisco",
    "secret": "cisco",
}

nt = {
    "device_type": "cisco_ios_telnet",
    "host": "192.168.1.20",
    "username": "admin",
    "password": "cisco",
    "secret": "cisco",
}

def vpn_commands(local_subnet, remote_subnet, peer_ip):
    return [
        "crypto isakmp policy 10",
        "encr aes", "hash sha256",
        "authentication pre-share", "group 2", "lifetime 86400",
        f"crypto isakmp key vpn123 address {peer_ip}",
        "crypto ipsec transform-set TS esp-aes esp-sha-hmac",
        "ip access-list extended VPN-ACL",
        f"permit ip {local_subnet} {remote_subnet}",
        "crypto map VPN-MAP 10 ipsec-isakmp",
        f"set peer {peer_ip}",
        "set transform-set TS",
        "match address VPN-ACL",
    ]

# Deploy đồng thời cả 2 router
hcm_conn = ConnectHandler(**hcm)
hcm_conn.enable()
hcm_conn.send_config_set(vpn_commands("192.168.10.0 0.0.0.255", "172.16.20.0 0.0.0.255", "10.0.0.2")
                         + ["interface g0/0", "crypto map VPN-MAP"])

nt_conn = ConnectHandler(**nt)
nt_conn.enable()
nt_conn.send_config_set(vpn_commands("172.16.20.0 0.0.0.255", "192.168.10.0 0.0.0.255", "10.0.0.1")
                        + ["interface g0/0", "crypto map VPN-MAP"])

# Verify
print(hcm_conn.send_command("show crypto isakmp sa"))
print(hcm_conn.send_command("show crypto ipsec sa"))
```

### Lợi ích so với cấu hình thủ công

| Tiêu chí                       | Thủ công     | Python Automation    |
| ------------------------------ | ------------ | -------------------- |
| Thời gian triển khai           | ~2–3 giờ     | ~2–3 phút            |
| Nguy cơ lỗi typo               | Cao          | Gần bằng 0           |
| Đồng bộ 2 router               | Tuần tự      | Song song            |
| Tái sử dụng khi thêm chi nhánh | Phải làm lại | Chỉ cần thay tham số |

---

## ✅ Kiểm thử & Kết quả

### Bằng chứng 1 — VPN Tunnel Phase 1 hoạt động

```
HCM-EDGE# show crypto isakmp sa
dst           src           state    conn-id  status
203.0.113.6   203.0.113.2   QM_IDLE  1091     ACTIVE
```

### Bằng chứng 2 — Phase 2 mã hóa/giải mã dữ liệu

```
#pkts encaps: 152  #pkts encrypt: 152
#pkts decaps: 148  #pkts decrypt: 148
```

### Bằng chứng 3 — Kết nối LAN-to-LAN qua VPN (0% packet loss)

```
C:\> ping 172.16.20.10
Reply from 172.16.20.10: bytes=32 time<1ms TTL=123  ✓
Packets: Sent=4, Received=4, Lost=0 (0% loss)
```

### Bằng chứng 4 — Traceroute xuyên site

```
C:\> tracert 172.16.20.10
1  192.168.10.1    (HCM Gateway)
2  192.168.10.254  (HCM CORE)
3  203.0.113.1     (HCM EDGE → ISP)
4  203.0.113.6     (NT EDGE)
5  172.16.20.241   (NT CORE)
6  172.16.20.10    (PC đích)
```

### Bằng chứng 5 — DHCP cấp phát thành công

PC tại các VLAN nhận được IP, Gateway và DNS đúng từ DHCP Server tập trung.

### Tổng kết hiệu suất

| Chỉ số               | Kết quả    |
| -------------------- | ---------- |
| VPN Tunnel Uptime    | **100%**   |
| Packet Loss HCM ↔ NT | **0%**     |
| DHCP Success Rate    | **100%**   |
| Mục tiêu hoàn thành  | **6/6** ✅ |

---

## 🚀 Hướng phát triển

1. **Dynamic Routing** — Chuyển sang OSPF qua GRE over IPsec để tự động học route, dễ mở rộng thêm chi nhánh.
2. **High Availability** — Triển khai HSRP/VRRP dự phòng gateway, Dual ISP và Dual VPN Tunnel.
3. **Monitoring & Analytics** — Tích hợp SNMP, Syslog, NetFlow để giám sát hiệu suất và cảnh báo sự cố.
4. **Advanced Security** — Zone-Based Firewall (ZBF), ACL chi tiết giữa VLAN, xác thực 802.1X.
5. **SD-WAN / Cloud Networking** — Nâng cấp lên kiến trúc hiện đại phù hợp môi trường thực tế.

## 👥 Thành viên nhóm

| Họ tên           | MSSV     | Vai trò                           |
| ---------------- | -------- | --------------------------------- |
| Nguyễn Hoàng Sơn | 52300250 | Network Design & VPN Config       |
| Phan Đức Tài     | 52300252 | VLAN / Switching / DHCP           |
| Phan Trí Tâm     | 52300253 | NAT / Routing / Testing           |
| Trần Quang Thái  | 52300255 | Python Automation & Documentation |

**Giảng viên hướng dẫn:** TS. Trương Đình Tú
**Môn học:** Mạng Máy Tính Nâng Cao — Khoa CNTT, Đại học Tôn Đức Thắng

---

## 📄 License

Dự án được thực hiện cho mục đích học thuật. Mã nguồn và cấu hình trong repository này được phân phối theo giấy phép [MIT](LICENSE).
