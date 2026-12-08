
import asyncio

from aiortc import (
    RTCPeerConnection,
    RTCConfiguration,
    RTCIceServer
)


async def main():

    # Configuración del servidor STUN
    # Con esta configuración se usa el servidor de google por defecto
    # apareceran candidatos host y srflx
    configA = None

    # Con esta configuración hacemos explícito que queremos usar el servidor de Google
    # Podemos usar otros servidores STUN de la misma forma
    # apareceran candidatos host y srflx

    configB = RTCConfiguration(
        iceServers=[
            RTCIceServer(
                urls="stun:stun.l.google.com:19302"
            )
        ]
    )

    # Con esta configuración hacemos explícito que NO queremos usar ningun servidor STUN
    # ni siquiera el de Google
    # solo apareceran candidatos host

    configC = RTCConfiguration(
        iceServers=[
        ]
    )

    # con esta configuración obtengo también los candidatos de tipo relay
    configD = RTCConfiguration(iceServers=[
        RTCIceServer( urls="stun:stun.l.google.com:19302"),
        RTCIceServer(urls="turn:global.relay.metered.ca:80",
                username="337f189c0bf26e1022e19f05",
                credential="pSwi01maZzQZTUAf")
    ])

    # con esta configuración obtengo candidatos de tipo relay y la transmisión se hará por TCP
    # en vez de por UDP
    configE = RTCConfiguration(iceServers=[
        RTCIceServer(urls="stun:stun.l.google.com:19302"),
        RTCIceServer(urls="turn:global.relay.metered.ca:80?transport=tcp",
                     username="337f189c0bf26e1022e19f05",
                     credential="pSwi01maZzQZTUAf")
    ])


    # Crear conexión WebRTC
    pc = RTCPeerConnection(configuration=configE)

    # Crear un canal de datos para activar ICE
    pc.createDataChannel("test")

    print("Recopilando candidatos ICE...\n")

    # Crear oferta e iniciar recopilación
    offer = await pc.createOffer()
    await pc.setLocalDescription(offer)

    # Obtener candidatos del SDP
    sdp = pc.localDescription.sdp

    candidatos = []

    for linea in sdp.splitlines():

        if linea.startswith("a=candidate:"):

            campos = linea.split()

            candidato = {
                "foundation": campos[0].split(":")[1],
                "protocolo": campos[2],
                "prioridad": campos[3],
                "direccion": campos[4],
                "puerto": campos[5],
                "tipo": campos[7]
            }

            candidatos.append(candidato)

    # Mostrar resultados
    print("CANDIDATOS ICE ENCONTRADOS")
    print("-" * 60)

    for i, c in enumerate(candidatos):

        print(f"\nCandidato {i + 1}")
        print("  Tipo:       ", c["tipo"])
        print("  Protocolo:  ", c["protocolo"])
        print("  Dirección:  ", c["direccion"])
        print("  Puerto:     ", c["puerto"])
        print("  Prioridad:  ", c["prioridad"])
        print("  Foundation: ", c["foundation"])

    print("\n" + "-" * 60)
    print("Total de candidatos:", len(candidatos))

    # Cerrar conexión
    await pc.close()


asyncio.run(main())
