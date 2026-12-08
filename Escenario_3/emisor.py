# sender.py
# Archivo: ./sender.py
# Emisor: captura cámara y crea offer. Envía registro primero.

import asyncio
import json
import cv2
from aiortc import RTCPeerConnection, RTCIceCandidate, RTCSessionDescription, VideoStreamTrack, RTCConfiguration, RTCIceServer
from av import VideoFrame
from websockets import connect
ofertas = []

class CameraVideoTrack(VideoStreamTrack):
    def __init__(self, device=0):
        super().__init__()
        self.cap = cv2.VideoCapture(device)

    async def recv(self):
        pts, time_base = await self.next_timestamp()
        ret, frame = self.cap.read()
        if not ret:
            await asyncio.sleep(0.1)
            return await self.recv()
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        avf = VideoFrame.from_ndarray(frame, format="rgb24")
        avf.pts = pts
        avf.time_base = time_base
        return avf

def mostrar_candidatos(sdp):
    print(f"\n--- Candidatos ICE ---")

    for linea in sdp.splitlines():
        if linea.startswith("a=candidate:"):
            print(linea)

    print(f"--- Fin candidatos ---\n")

async def cleanup_client(id):
    global ofertas

    pc = None
    for item in ofertas:
        if item["id"] == id:
            pc = item["conexion"]
            break

    if not pc:
        print("No he encontrado conexión para el receptor:", id)
        return

        # Detener tracks (NO async)
    for sender in pc.getSenders():
        if sender.track:
            sender.track.stop()

    # Cerrar PeerConnection
    if pc.connectionState != "closed":
        await pc.close()

    # Eliminar de la lista
    ofertas = [item for item in ofertas if item["id"] != id]

    print(f"Conexión cerrada para receptor {id}")


async def run(server_url: str, stream_id: str):
    global cameraTrack, ofertas

    async with connect(server_url) as ws:
        print("Voy a registrarme como emisor del video")
        await ws.send(json.dumps({"type": "registro", "role": "emisor"}))
        async for raw in ws:
            data = json.loads(raw)
            if data.get("type") == "receptor":
                id = data.get("id")
                print("Recibo una petición del receptor: ", id)
                config = RTCConfiguration(iceServers=[
                    RTCIceServer(urls="stun:stun.l.google.com:19302"),
                ])
                pc = RTCPeerConnection(config)


                # creo un nuevo track para este cliente
                pc.addTrack(cameraTrack)

                offer = await pc.createOffer()
                await pc.setLocalDescription(offer)
                # Obtener candidatos del SDP
                sdp = pc.localDescription.sdp
                # Muestro los candidatos que ha generado el emisor
                mostrar_candidatos(sdp)
                ofertas.append({
                    'id': id,
                    'conexion': pc
                })

                await ws.send(json.dumps(
                    {"type": "sdp", "role": "emisor", "id": id, "sdp": pc.localDescription.sdp,
                     "sdp_type": pc.localDescription.type}))
                print("Envio oferta para el receptor: ", id)

            if data.get("type") == "sdp":
                id = data.get("id")
                print("Recibo aceptación del receptor: ", id)
                desc = RTCSessionDescription(sdp=data["sdp"], type=data["sdp_type"])
                for item in ofertas:
                    if item["id"] == id:
                        pc = item["conexion"]
                        break

                await pc.setRemoteDescription(desc)


            if data.get("type") == "client-disconnect":
                id = data.get("id")
                print("Se desconecta el cliente: ", id)
                await cleanup_client(id)
                print("Ya he eliminado el envío al cliente: ", id)



if __name__ == "__main__":
    cameraTrack = CameraVideoTrack()
    # sustituir por la IP del servidor de señalización
    server = "ws://127.0.0.1:8108"
    sid = "mi_stream"
    asyncio.run(run(server, sid))
