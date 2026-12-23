import sys, certifi
certifi.where=lambda:'/root/.ccr/ca-bundle.crt'
import asyncio, edge_tts
voice,out=sys.argv[1],sys.argv[2]
lines=[l.strip() for l in open(sys.argv[3]) if l.strip()]
async def main():
    for i,t in enumerate(lines):
        await edge_tts.Communicate(t,voice,rate="+0%",pitch="-3Hz").save(f"{out}_{i}.mp3")
asyncio.run(main())
