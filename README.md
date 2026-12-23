# FF Glory Bot

## লগইন
- USER  → PARTHO / DEVPARTHO  (শুধু মনিটর)
- ADMIN → DEVPARTHO / DEVPARTHO (START/STOP/RESET/কনফিগ)

## সেটআপ
1. এমুলেটরে FF, ৭২০p ল্যান্ডস্কেপ, ADB অন, প্রতি ইনস্ট্যান্স আলাদা গেস্ট
2. pip install -r requirements.txt
3. টেম্পলেট ক্যাপচার: python capture.py emulator-5554 lobby_home
4. config.yaml-এ গিল্ড আইডি, layout.yaml-এ কোঅর্ডিনেট
5. python run.py → http://localhost:5000

## লাগবে টেম্পলেট
lobby_home, login_guest, in_guild, guild_tab, guild_search, join_btn,
play, mode_br, squad, invite, friend_tab, accept, ready, start,
jump, fire, exit, result_ok, in_match

## গেস্ট জেনারেট
python guest_gen.py --device emulator-5554 --count 20 --bind-wait 120
