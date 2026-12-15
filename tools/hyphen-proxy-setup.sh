#!/bin/bash
# 피나 — 하이픈 전용 중계 서버 설정 (AWS Lightsail 서울, Ubuntu)
# 하이픈(api.hyphen.im) HTTPS 통로만 열어주고 다른 곳은 모두 막음. 비밀번호가 있어야 쓸 수 있음.
set -e
PW=$(openssl rand -hex 16)
sudo apt-get update -y
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y tinyproxy
sudo tee /etc/tinyproxy/tinyproxy.conf > /dev/null <<CONF
User tinyproxy
Group tinyproxy
Port 8888
Timeout 120
LogFile "/var/log/tinyproxy/tinyproxy.log"
LogLevel Notice
MaxClients 50
BasicAuth fina ${PW}
ConnectPort 443
Filter "/etc/tinyproxy/filter"
FilterType ere
FilterDefaultDeny Yes
FilterURLs Off
DisableViaHeader Yes
CONF
echo '^api\.hyphen\.im$' | sudo tee /etc/tinyproxy/filter > /dev/null
sudo systemctl enable tinyproxy
sudo systemctl restart tinyproxy
IP=$(curl -s https://checkip.amazonaws.com)
echo
echo "=========================================================="
echo " 설정 완료. 아래 한 줄을 Render 환경변수 HYPHEN_PROXY 값으로 넣으세요"
echo " (채팅·메일에 붙여넣지 마세요)"
echo
echo "   http://fina:${PW}@${IP}:8888"
echo
echo " 하이픈에 등록 요청할 고정 IP:  ${IP}"
echo "=========================================================="
