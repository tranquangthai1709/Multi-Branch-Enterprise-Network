from netmiko import ConnectHandler

# ===========================
# THÔNG TIN ROUTER QUẢN LÝ
# ===========================
hcm = {
    "device_type": "cisco_ios_telnet",
    "host": "192.168.1.10",     # HCM-EDGE MGMT IP
    "username": "admin",
    "password": "cisco",
    "secret": "cisco",
}

nt = {
    "device_type": "cisco_ios_telnet",
    "host": "192.168.1.20",     # NT-EDGE MGMT IP
    "username": "admin",
    "password": "cisco",
    "secret": "cisco",
}

# ===========================
# LỆNH VPN (TẠO THEO THAM SỐ)
# ===========================
def vpn_commands(local_subnet, remote_subnet, peer_ip):
    return [
        # PHASE 1 – IKE
        "crypto isakmp policy 10",
        "encr aes",
        "hash sha256",
        "authentication pre-share",
        "group 2",
        "lifetime 86400",

        # KEY
        f"crypto isakmp key vpn123 address {peer_ip}",

        # PHASE 2 – IPsec Transform Set
        "crypto ipsec transform-set TS esp-aes esp-sha-hmac",

        # ACL Interesting Traffic
        "ip access-list extended VPN-ACL",
        f"permit ip {local_subnet} {remote_subnet}",

        # Crypto map
        "crypto map VPN-MAP 10 ipsec-isakmp",
        f"set peer {peer_ip}",
        "set transform-set TS",
        "match address VPN-ACL",
    ]


# ===========================
# 1. CẤU HÌNH HCM-EDGE
# ===========================
print("\n===== ĐANG KẾT NỐI HCM-EDGE =====")
hcm_conn = ConnectHandler(**hcm)
hcm_conn.enable()

cmd_hcm = vpn_commands(
    "192.168.10.0 0.0.0.255",   # HCM LAN
    "172.16.20.0 0.0.0.255",    # NT LAN
    "10.0.0.2"                  # NT WAN
)

cmd_hcm += [
    "interface g0/0",           # Interface WAN
    "crypto map VPN-MAP"
]

print(hcm_conn.send_config_set(cmd_hcm))
print("HCM-EDGE cấu hình xong!")


# ===========================
# 2. CẤU HÌNH NT-EDGE
# ===========================
print("\n===== ĐANG KẾT NỐI NT-EDGE =====")
nt_conn = ConnectHandler(**nt)
nt_conn.enable()

cmd_nt = vpn_commands(
    "172.16.20.0 0.0.0.255",    # NT LAN
    "192.168.10.0 0.0.0.255",   # HCM LAN
    "10.0.0.1"                  # HCM WAN
)

cmd_nt += [
    "interface g0/0",
    "crypto map VPN-MAP"
]

print(nt_conn.send_config_set(cmd_nt))
print("NT-EDGE cấu hình xong!")


# ===========================
# 3. KIỂM TRA TRẠNG THÁI VPN
# ===========================
print("\n===== KIỂM TRA VPN HCM-EDGE =====")
print(hcm_conn.send_command("show crypto isakmp sa"))
print(hcm_conn.send_command("show crypto ipsec sa"))

print("\n===== KIỂM TRA VPN NT-EDGE =====")
print(nt_conn.send_command("show crypto isakmp sa"))
print(nt_conn.send_command("show crypto ipsec sa"))

hcm_conn.disconnect()
nt_conn.disconnect()

print("\n🎉 HOÀN TẤT! VPN đã cấu hình cho cả 2 router 🎉")
