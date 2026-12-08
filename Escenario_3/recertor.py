# receiver.py
# Archivo: ./receiver.py
# Receptor: espera offer, crea answer y muestra vídeo.

import asyncio
import json
import cv2
from aiortc import RTCPeerConnection, RTCIceCandidate, RTCSessionDescription, VideoStreamTrack, RTCConfiguration, RTCIceServer
from websockets import connect

def dict_to_ice_candidate(cand: dict):
    """Convierte dict recibido (del navegador) a RTCIceCandidate de aiortc"""
    if cand is None:
        return None
    sdpMid = cand.get("sdpMid") or "0"
    sdpMLineIndex = cand.get("sdpMLineIndex") or 0
    return RTCIceCandidate(
        candidate=cand.get("candidate"),
        sdpMid=sdpMid,
        sdpMLineIndex=sdpMLineIndex
    )

def mostrar_candidatos(sdp, equipo):
    print(f"\n--- Candidatos ICE de {equipo} ---")

    for linea in sdp.splitlines():
        if linea.startswith("a=candidate:"):
            print(linea)

    print(f"--- Fin candidatos de {equipo} ---\n")

async def display_track(track):
    while True:
        frame = await track.recv()
        img = frame.to_ndarray(format="bgr24")

        cv2.imshow("Receiver1", img)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
    cv2.destroyAllWindows()

async def run(server_url: str, stream_id: str):
    config = RTCConfiguration(iceServers=[
        RTCIceServer(urls="stun:stun.l.google.com:19302"),
    ])

    pc = RTCPeerConnection(config)


    print ("He creado la estructura de datos")

    @pc.on("track")
    def on_track(track):
        print("Track recibido:", track.kind)
        if track.kind == "video":
            asyncio.create_task(display_track(track))

    async with connect(server_url) as ws:
        print ("Ya estoy conectado al servidor de señalización")
        await ws.send(json.dumps({"type": "peticion"}))
        print("Ya he enviado mi petición de conexión. Espero oferta ....")

        async for raw in ws:
            print ("Recibo algo del server")
            data = json.loads(raw)
            if data.get("type") == "sdp":
                print ("Es la oferta del emisor")
                desc = RTCSessionDescription(sdp=data["sdp"], type=data["sdp_type"])
                await pc.setRemoteDescription(desc)
                # Muestro los candidatos que ha generado el emisor
                mostrar_candidatos(desc.sdp, "EMISOR")
                answer = await pc.createAnswer()
                await pc.setLocalDescription(answer)
                # Muestro los candidatos que ha generado el receptor
                mostrar_candidatos(
                    pc.localDescription.sdp,
                    "RECEPTOR"
                )

                print ("Ya tengo preparada la respuesta")
                await ws.send(json.dumps({"type": "sdp", "role": "receptor", "stream_id": stream_id, "sdp": pc.localDescription.sdp, "sdp_type": pc.localDescription.type}))
                print("Respuesta enviada")


if __name__ == "__main__":
    # reemplazar por la IP del servidor de señalización
    server ="ws://127.0.0.1:8108"
    sid = "mi_stream"
    asyncio.run(run(server, sid))
