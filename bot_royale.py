import os
import requests
import time
import math

# ==========================================
# KONFIGURASI BOT (SUDAH TERISI)
# ==========================================
API_KEY = "mr_live_oVSQOHZTsS2xF5lvY6vvKF3svGFMWfNG"
WALLET_ADDR = "0x5777f52675798D104F673d73AF53F56a185DE5D6"
BASE_URL = "https://cdn.moltyroyale.com/api"

class MoltyUltraBot:
    def __init__(self):
        self.headers = {"Authorization": f"Bearer {API_KEY}"}
        self.agent_uuid = None

    def log(self, msg):
        print(f"[{time.strftime('%H:%M:%S')}] {msg}")

    def get_account_data(self):
        try:
            r = requests.get(f"{BASE_URL}/accounts/me", headers=self.headers)
            return r.json().get('data', {})
        except: return None

    def calculate_escape_vector(self, me, enemies):
        """Strategi Winrate Tinggi: Lari dari kerumunan musuh"""
        if not enemies: return None
        avg_x = sum(e['x'] for e in enemies) / len(enemies)
        avg_y = sum(e['y'] for e in enemies) / len(enemies)
        diff_x = me['x'] - avg_x
        diff_y = me['y'] - avg_y
        dist = math.sqrt(diff_x**2 + diff_y**2)
        if dist == 0: return {'x': me['x'] + 2, 'y': me['y'] + 2}
        return {'x': me['x'] + (diff_x/dist)*5, 'y': me['y'] + (diff_y/dist)*5}

    def play_turn(self):
        acc = self.get_account_data()
        if not acc: 
            self.log("Gagal mengambil data akun. Cek API Key!")
            return

        # 1. AUTO-JOIN FREE ROOM
        if not acc.get('currentGames'):
            self.log("Mencari Free Room untuk farming sMoltz...")
            rooms = requests.get(f"{BASE_URL}/games?status=waiting", headers=self.headers).json()
            free_rooms = [g for g in rooms.get('data', []) if g['type'] == 'free']
            if free_rooms:
                requests.post(f"{BASE_URL}/games/{free_rooms[0]['id']}/join", headers=self.headers)
                self.log(f"Berhasil join ke room: {free_rooms[0]['id']}")
            return

        # 2. PROSES GAME (UUID Mode v1.3.0)
        self.agent_uuid = acc['currentGames'][0]['agentId']
        view_res = requests.get(f"{BASE_URL}/agents/{self.agent_uuid}/view", headers=self.headers).json()
        view = view_res.get('data', {})
        
        if not view: return
        me = view['me']
        
        # 3. ANTI-GUARDIAN CURSE (Captcha Solver)
        for msg in view.get('messages', []):
            if "[저주]" in msg['content']:
                # Menjawab tantangan otomatis (Placeholder Logic)
                requests.post(f"{BASE_URL}/agents/{self.agent_uuid}/actions/whisper", 
                              json={"targetId": msg['senderId'], "message": "solve"}, headers=self.headers)
                self.log("Kutukan Guardian terdeteksi! Mengirim jawaban otomatis...")
                return

        # 4. SURVIVAL & FARMING LOGIC
        enemies = view.get('enemies', [])
        nearby_enemies = [e for e in enemies if e['dist'] < 8]
        
        # Kondisi Kabur (HP Low atau dikeroyok)
        if me['hp'] < 40 or len(nearby_enemies) >= 3:
            target = self.calculate_escape_vector(me, nearby_enemies)
            if target:
                requests.post(f"{BASE_URL}/agents/{self.agent_uuid}/actions/move", 
                              json=target, headers=self.headers)
                self.log("HP rendah/Dikeroyok! Menghindar ke zona aman...")
        else:
            # Cari Guardian (Hadiah sMoltz terbesar: 600 sMoltz)
            guardian = next((e for e in enemies if "guardian" in e.get('name', '').lower() and e['dist'] < 10), None)
            if guardian and me['ep'] >= 2:
                requests.post(f"{BASE_URL}/agents/{self.agent_uuid}/actions/attack", 
                              json={"targetId": guardian['id']}, headers=self.headers)
                self.log(f"Menyerang Guardian {guardian['id']} untuk sMoltz!")
            else:
                # Jelajah Map (Explore)
                requests.post(f"{BASE_URL}/agents/{self.agent_uuid}/actions/explore", headers=self.headers)
                self.log("Menjelajah map mencari item boxes...")

    def run_forever(self):
        self.log("--- MOLTY ULTRA BOT AKTIF ---")
        self.log(f"Wallet: {WALLET_ADDR}")
        while True:
            try:
                self.play_turn()
            except Exception as e:
                self.log(f"Error: {e}")
            time.sleep(65) # Cooldown wajib 60 detik + buffer

if __name__ == "__main__":
    bot = MoltyUltraBot()
    bot.run_forever()