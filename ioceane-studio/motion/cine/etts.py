"""etts.py voice rate pitch out.mp3 text  (Edge neural TTS through the session proxy CA)"""
import sys, certifi, asyncio
certifi.where = lambda: '/root/.ccr/ca-bundle.crt'
import edge_tts
v, rate, pitch, out, text = sys.argv[1:6]
async def main():
    await edge_tts.Communicate(text, v, rate=rate, pitch=pitch).save(out)
asyncio.run(main())
