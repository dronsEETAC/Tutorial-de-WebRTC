# instalar
'''pip install flask flask-socketio simple-websocket
pip install "python-socketio[asyncio_client]"
aiohttp
'''


from flask import Flask, render_template
from flask_socketio import SocketIO, emit
from flask import request

app = Flask(__name__)
app.config["SECRET_KEY"] = "webrtc-demo"

socketio = SocketIO(
    app,
    cors_allowed_origins="*",
    async_mode="threading"
)

emisor_sid = None
receptores = {}
roles = {}



@app.route("/")
def inicio():
    return render_template('index.html')

@socketio.on("registro")
def registro(data):
    global emisor_sid
    role = data.get("role")
    roles[request.sid] = role
    print("Registro:", role, request.sid)
    if role == "emisor":
        emisor_sid = request.sid
        print("Emisor registrado")
    elif role == "receptor":
        receptor_id = request.sid
        receptores[receptor_id] = request.sid
        print("Nuevo receptor:", receptor_id)

        # informo al emisor de que hay un nuevo receptor
        if emisor_sid is not None:
            socketio.emit(
                "receptor",
                {"id": receptor_id},
                to=emisor_sid
            )

        else:
            print("Todavía no hay emisor conectado")


@socketio.on("signal")
def signal(data):
    # recibo una oferta o una aceptación que la reencamino a donde toque
    receptor_id = data.get("id")
    role = data.get("role")
    if role == "emisor":
        destino = receptores.get(receptor_id)
    elif role == "receptor":
        destino = emisor_sid
    else:
        return

    if destino is None:
        print("Destino no encontrado:", receptor_id)
        return

    socketio.emit(
        "sdp",
        {
            "id": receptor_id,
            "sdp": data["sdp"],
            "sdp_type": data["sdp_type"]
        },
        to=destino
    )


@socketio.on("disconnect")
def desconectar():

    global emisor_sid

    sid = request.sid
    role = roles.pop(sid, None)

    print("Desconectado:", role, sid)

    if role == "emisor":

        emisor_sid = None

    elif role == "receptor":

        receptores.pop(sid, None)

        if emisor_sid is not None:

            socketio.emit(
                "client-disconnect",
                {"id": sid},
                to=emisor_sid
            )


if __name__ == "__main__":

    print("Servidor Flask + WebSocket iniciado")

    socketio.run(
        app,
        host="0.0.0.0",
        port=5000,
        debug=False,
        allow_unsafe_werkzeug=True
    )
