
import asyncio
import cv2

import socketio

from aiortc import (
    RTCPeerConnection,
    RTCSessionDescription,
    VideoStreamTrack,
    RTCConfiguration,
    RTCIceServer
)

from av import VideoFrame


# Cliente Socket.IO
sio = socketio.AsyncClient()

# Conexiones WebRTC
ofertas = {}

# Cámara
cameraTrack = None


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

        frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        avf = VideoFrame.from_ndarray(
            frame,
            format="rgb24"
        )

        avf.pts = pts
        avf.time_base = time_base

        return avf


def mostrar_candidatos(sdp):

    print("\n--- Candidatos ICE ---")

    for linea in sdp.splitlines():

        if linea.startswith("a=candidate:"):
            print(linea)

    print("--- Fin candidatos ---\n")


async def cleanup_client(receptor_id):

    pc = ofertas.pop(receptor_id, None)

    if pc is not None:

        await pc.close()

        print("Conexión cerrada:", receptor_id)


@sio.on("connect")
async def conectado():

    print("Conectado al servidor de señalización")

    await sio.emit(
        "registro",
        {"role": "emisor"}
    )


@sio.on("receptor")
async def nuevo_receptor(data):

    receptor_id = data["id"]

    print("Nuevo receptor:", receptor_id)

    config = RTCConfiguration(
        iceServers=[
            RTCIceServer(
                urls="stun:stun.l.google.com:19302"
            )
        ]
    )

    pc = RTCPeerConnection(config)

    ofertas[receptor_id] = pc

    pc.addTrack(cameraTrack)

    offer = await pc.createOffer()

    await pc.setLocalDescription(offer)

    sdp = pc.localDescription.sdp

    mostrar_candidatos(sdp)

    await sio.emit(
        "signal",
        {
            "role": "emisor",
            "id": receptor_id,
            "sdp": sdp,
            "sdp_type": pc.localDescription.type
        }
    )

    print("Oferta enviada:", receptor_id)


@sio.on("sdp")
async def recibir_respuesta(data):

    receptor_id = data["id"]

    pc = ofertas.get(receptor_id)

    if pc is None:
        print("No encuentro la conexión:", receptor_id)
        return

    print("Respuesta SDP recibida:", receptor_id)

    desc = RTCSessionDescription(
        sdp=data["sdp"],
        type=data["sdp_type"]
    )

    await pc.setRemoteDescription(desc)

    print("Conexión negociada:", receptor_id)


@sio.on("client-disconnect")
async def receptor_desconectado(data):

    receptor_id = data["id"]

    print("Se desconecta:", receptor_id)

    await cleanup_client(receptor_id)


@sio.on("disconnect")
async def desconectado():

    print("Desconectado del servidor")


async def main():

    global cameraTrack

    cameraTrack = CameraVideoTrack(device=0)

    try:

        await sio.connect(
            "http://127.0.0.1:5000",
            transports=["websocket"]
        )

        await sio.wait()

    finally:

        for receptor_id in list(ofertas.keys()):
            await cleanup_client(receptor_id)

        cameraTrack.cap.release()


if __name__ == "__main__":

    asyncio.run(main())
