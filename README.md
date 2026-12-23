# Tutorial de WebRTC   

## Introducción   

La transmisión de video es una de las funcionalidades principales en muchas aplicaciones de los drones. El caso particular de la transmisión del stream de video a través de internet es particularmente importante porque permite a personas que están físicamente lejos ver las imágenes en tiempo real. Existen varias tecnologías que permiten implementar esta funcionalidad. En este tutorial vamos a aprender cómo funciona WebRTC.   
 
WebRTC (*Web Real-Time Communication*) es una tecnología que permite transmitir audio, vídeo y datos en tiempo real a través de internet con muy poca latencia. A grandes rasgos el funcionamiento es el siguiente:   

1. El emisor y el receptor intercambian información sobre sus ubicaciones en internet (por ejemplo, sus IP). A ese proceso le llamamos señalización.
2. Una vez se han puesto de acuerdo entonces se establece un flujo de datos (por ejemplo, frames de video) usando UDP.
   
Como es bien sabido, el protocolo UDP no se ocupa de recuperar paquetes perdidos (como sí que hace TCP). A cambio, permite una mayor fluidez en el tráfico de datos, lo cual es ideal para transmisión de video, puesto que la pérdida de algún frame no es grave y una pobre fluidez sí que lo es.    

Para el estudio de WebRTC vamos a considerar a continuación 5 escenarios de complejidad creciente, que se describen en los apartados siguientes.  

## Escenario 1: Emisor y receptor conectados a la misma LAN   

En este caso ambos actores (emisor del vídeo y receptor) tienen acceso al otro conociendo su IP. No necesitan ningún intermediario para implementar el proceso de señalización y establecer el flujo de datos mediante UDP.    

Los códigos correspondientes a este escenario están en la carpeta *Escenario_1*. Es necesario instalar las librerías *aiortc*, *websockets* y *opencv-python*.    

El proceso es esencialmente el siguiente:    

1. El emisor crea un websocket y queda a la espera de conexiones al puerto 9999
2. El receptor se conecta al websocket. Si ambos están en el mismo portátil, el receptor se conecta a *“localhost”*. Si están en portátiles diferentes, pero en la misma LAN, entonces el receptor se conecta a la IP del emisor.
3. Cuando el emisor detecta que alguien se ha conectado al websocket entonces le envía una oferta. Se inicia así el proceso de señalización.
4. Cuando el receptor recibe la oferta responde con una aceptación. En ese proceso de señalización, la oferta y la aceptación contienen información (por ejemplo, IPs) que permite a WebRTC establecer el flujo de datos UDP.
5. Acabado el proceso de señalización, el emisor envía los frames al receptor. La variable *FPS* indica cuántos frames se enviarán por segundo. En el código que se facilita ese valor es 5, por lo que la fluidez será escasa. Será necesario subir ese valor significativamente.
   
   <img width="1500" height="500" alt="escenario1" src="https://github.com/user-attachments/assets/f1b6190b-6db8-49d9-91f7-92182db92df9" />

   
## Escenario 2: Emisor y receptor conectados a distintas LANs    

```mermaid
sequenceDiagram
    participant E as Emisor
    participant S as Servidor de señalización
    participant R as Receptor
    E->>S: registro (role=emisor)
    R->>S: peticion
    S->>E: receptor (id)
    E->>S: oferta SDP (id)
    S->>R: oferta SDP
    R->>S: respuesta SDP
    S->>E: respuesta SDP (id)
    Note over E,R: Fin de la señalización
    E-->>R: vídeo (SRTP sobre UDP, directo entre emisor y receptor)
```
En este caso emisor y receptor no pueden conectarse directamente para realizar el proceso de señalización. Es necesario usar un servidor con IP pública al que puedan conectarse ambos. Ese servidor hará de intermediario durante el proceso de señalización. Por eso se denomina servidor de señalización.    

Los códigos correspondientes a este escenario (emisor, receptor y servidor de señalización) están en la carpeta *Escenario_2*. La idea principal es sencilla. Tanto emisor como receptor se conectan al servidor que lo único que hace es encaminar de uno a otro los mensajes que se envían (oferta y aceptación) durante el proceso de señalización. En este caso, los mensajes deben estar etiquetados con un campo que llamamos *“role”* para que el servidor sepa de dónde viene cada mensaje.   

El código es algo más complicado de lo estrictamente necesario, porque se ha previsto que pueda haber varios receptores. Para ello, el servidor mantiene una lista de receptores conectados y el emisor mantiene una lista de ofertas. Los mensajes están también etiquetados con un identificador de receptor. Por ejemplo, cuando el servidor recibe la conexión de un nuevo receptor envía un mensaje al emisor indicando que debe enviar una oferta a un nuevo receptor. El emisor prepara la oferta, la envía y la guarda. El servidor reenvía la oferta al receptor correspondiente y luego reenvía su respuesta al emisor. Finalmente, el emisor registra el nuevo track para enviar el stream de video al nuevo receptor. La complejidad añadida se debe a esta gestión de ofertas y aceptaciones de diferentes receptores.     

El código está preparado para que los tres códigos se ejecuten en el mismo portátil. En un escenario real, el servidor se ejecutaría en una máquina con IP pública, a la que tanto emisor como receptores se conectarían.    

<img width="3328" height="1396" alt="escenario2" src="https://github.com/user-attachments/assets/7d90296e-7f85-42b5-a31b-466d51c036a2" />


## Escenario 3: Emisor y receptor en diferentes LAN, pero necesitan servidor STUN    

El escenario anterior tiene el problema de que al estar emisor y receptor en diferentes LAN puede ser imposible canalizar el flujo de datos sin más información sobre cómo enrutar los paquetes. Que el emisor y el receptor intercambien sus IP no será suficiente en la mayoría de los casos, al ser IPs de diferentes LANs. La conexión solo podrá establecerse en algunos casos particulares (por ejemplo, si todos los implicados están en misma VPN).    

En general, el emisor y el receptor necesitarán el apoyo de un servidor STUN (*Session Traversal Utilities for NAT*) cuyo rol es ayudar a un dispositivo a descubrir la dirección IP pública y el puerto desde el que es visible en Internet. El proceso es el siguiente:    

1. El emisor se conecta a un servidor STUN que le envía candidatos ICE (*Interactive Connectivity Establishment*). Cada candidato es una estructura de datos con información sobre una posible vía de acceso al emisor desde internet. Puesto que puede haber varias vías, el servidor STUN puede facilitar varios candidatos.
2. El emisor acumula los candidatos que le envía el servidor STUN y cuando los tiene todos los envía en la propia oferta al receptor, a través del servidor de señalización.
3. El receptor también pide candidatos a un servidor STUN, los acumula y los envía al emisor en la propia aceptación.
4. Con esta información, emisor y receptor ya sí pueden establecer el flujo de datos por UDP.
   
Existen servidores STUN públicos y gratuitos ideales para realizar pruebas, como las que contiene este tutorial. Uno recomendado es este:   

stun.l.google.com:19302    

También hay páginas web que permiten explorar el concepto. Por ejemplo, esta:    

https://openreplay.com/es/tools/webrtc-ice-test/    
 
Usando esta web se pueden pedir candidatos para el propio portátil al servidor STUN de Google. Entre las respuestas que se obtienen aparecerán candidatos de tipo *host* y de tipo *srflx*. Los de tipo *host* indican la IP/puerto local en el que puede encontrarse el portátil. Estos candidatos son suficientes para el caso de que emisor y receptor estén en la misma LAN (el escenario 1). Cada candidato *srflx* indica en qué IP/puerto público puede encontrarse el portátil desde internet. Estos son los candidatos que se necesitan cuando emisor y receptor están en distintas LAN.     
 
Veamos ahora los códigos de emisor, receptor y servidor de señalización. Para empezar, el emisor pide ayuda del servidor STUN de Google. Lo hace para cada conexión con un nuevo receptor. Cuando el emisor ejecuta esta operación:
```
await pc.setLocalDescription(offer)
```
se realiza la recopilación de todos los candidatos, que se incorporan a la estructura de datos de la oferta que se envía al servidor de señalización, para que éste la retransmita al receptor. Con propósito didáctico se ha añadido al código del emisor una función que escribe en consola la lista de candidatos que se han recopilado. Naturalmente, esa función no es necesaria para que el sistema funcione.    
 
Cuando el receptor recibe la oferta hace:   
```
await pc.setRemoteDescription(desc)
```
En ese momento recibe e incorpora los candidatos del emisor. También se ha añadido aquí la operación de escribir en consola los candidatos del emisor, que naturalmente coincidirán con los que escribió el emisor en su consola. Cuando el receptor hace:    
```
await pc.setLocalDescription(answer)
```
recopila sus candidatos, que enviará al emisor en su aceptación, a través del servidor.    

Una vez intercambiados los candidatos mediante el proceso descrito, WebRTC se encarga de seleccionar las mejores opciones para establecer el flujo de datos entre emisor y receptor.    

Es importante entender que incluso aunque no se solicite el soporte del servidor STUN, como ocurre en los escenarios 1 y 2, WebRTC usa candidatos de tipo *host*, que obtiene sin necesidad del servidor STUN. Eso puede comprobarse usando en los códigos de los escenarios 1 y 2 las funciones de mostrar en consola los candidatos.   

Sobre el papel, en los escenarios 1 y 2 solo deberían aparecer candidatos de tipo *host*. Sin embargo, puede observarse que también aparecen candidatos de tipo *srflx*. Esto se debe a que, en realidad, la librería aiortc usa por defecto el servidor STUN de Google, aunque no lo indiquemos al crear la conexión. Por tanto, el escenario 3 también funcionaría aunque no explicitemos el uso del servidor STUN. No obstante, conviene aprender cómo solicitar el apoyo de un servidor STUN que no necesariamente tiene por qué ser el de Google.    

El script *test_ICE.py* permite experimentar con esta cuestión. Aparecen tres configuraciones para la conexión:     
```
# Configuración del servidor STUN
# Con configA se usa el servidor de google por defecto
# apareceran candidatos host y srflx
configA = None

# Con configB hacemos explícito que queremos usar el servidor de Google
# Podemos usar otros servidores STUN de la misma forma
# apareceran candidatos host y srflx

configB = RTCConfiguration(
    iceServers=[
        RTCIceServer(
            urls="stun:stun.l.google.com:19302"
        )
    ]
)

# Con configC hacemos explícito que NO queremos usar ningun servidor STUN
# ni siquiera el de Google
# solo apareceran candidatos host

configC = RTCConfiguration(
    iceServers=[
    ]
)

# Crear conexión WebRTC (elegir la configuracion deseada)
pc = RTCPeerConnection(configuration=configA)
```

  <img width="3328" height="1396" alt="escenario3" src="https://github.com/user-attachments/assets/18cba9b7-0303-4a81-bc97-10a5f2b67c73" />

## Escenario 4: Se necesita servidor TURN   

Si emisor y receptor están en LAN diferentes, en ocasiones no es suficiente con la información proporcionada por el servidor STUN para establecer la conexión. Eso ocurre cuando las LANs implicadas tienen restricciones de accesibilidad, debido a cortafuegos. En esas ocasiones es necesario la colaboración de un servidor TURN (*Traversal Using Relays around NAT*).    

El servidor TURN nos ofrecerá candidatos de tipo *relay*. Usando ese tipo de candidatos, WebRTC establece un canal de comunicación entre el emisor y el receptor que pasa por el servidor TURN, que ahora no solo proporciona candidatos, sino que también reencamina el flujo de datos. Por tanto, cuando se usa un servidor TURN cabe esperar una menor fluidez en el stream de vídeo, que debe pasar por el servidor TURN.    

También existen servidores TURN públicos y gratuitos, aunque los más usados requieren registrarse para obtener claves de acceso. Un ejemplo recomendable es:    

https://www.metered.ca/tools/openrelay/    
 
En el script *test_ICE.py* puede encontrarse también la configuración *configD* que muestra cómo usar un servidor TURN, proporcionando claves de acceso para una cuenta de demostración. Cualquiera puede registrarse y obtener sus propias claves de acceso. Si en el programa de test se usa esa configuración entonces se obtendrán candidatos de tipo *relay* (además de los candidatos de tipo *host* y *srflx*).     

No se proporcionan códigos para el escenario 4, porque son exactamente los mismos que los códigos del escenario 3, excepto la configuración de la conexión (debe usarse *configD*).     

<img width="3433" height="1447" alt="escenario4" src="https://github.com/user-attachments/assets/519572a3-b368-48cc-9c78-c5fc1763a262" />


## Escenario 5: El caso de las web apps    

Un caso de especial interés es el de una web app. En este caso, el propio servidor web puede actuar también de servidor de señalización y el receptor es un programa en javascript, no en Python. El interés radica en que con una web app el stream de video se puede ver en cualquier navegador que se conecte al servidor web.    

El código de un ejemplo sencillo se encuentra en la carpeta *Escenario_5*. El servidor web está implementado en *Flask*. El código del cliente web está en *index.html* (carpeta templates). El servidor web ofrece un websocket al que deben conectarse el emisor y el cliente web para realizar el proceso de señalización. Para ello es necesario instalar las librerías *flask*, *flask-socketio* y *aiohttp*.     

El emisor del video es ligeramente diferente a los casos anteriores porque la señalización no se hace mediante websockets sino mediante Socket.IO. Eso afecta a la forma de enviar los mensajes, pero no a la lógica del proceso de señalización.   
 
El código javascript del cliente web también implementa la lógica de la señalización, aunque usa una librería diferente a la que se usa en Python (*aiortc*), por lo que las funciones son algo distintas.    
 
El código puede probarse poniendo en marcha en el mismo portátil el emisor, el servidor web, conectando el dispositivo móvil a la misma Wifi que el portátil y accediendo con el navegador a la IP/puerto que muestre el servidor al ponerse en marcha. Naturalmente, en un entorno de producción el servidor debe estar instalado en una máquina con IP pública para que puedan conectarse desde cualquier sitio con conexión a internet tanto el emisor como los navegadores.   

 <img width="3776" height="1578" alt="escenario5" src="https://github.com/user-attachments/assets/6d7b1095-f8e7-492c-8aff-fc8e49994630" />


## Observaciones adicionales    

En ciertas ocasiones, incluso usando el servidor TURN puede ser imposible establecer conexión usando UDP. WebRTC también puede establecer un flujo de comunicación usando TCP, con el consiguiente deterioro de la fluidez puesto que TCP incurre en retardos debidos a una gestión de flujo más compleja. Para usar esta opción simplemente hay que indicarlo en la configuración de la conexión, como muestra la siguiente configuración, que usa el servidor TURN de Metered:    
```
configE = RTCConfiguration(iceServers=[
    RTCIceServer( urls="stun:stun.l.google.com:19302"),
    RTCIceServer(urls="turn:global.relay.metered.ca:80?transport=tcp",
            username="xxxxxxxxxxxxxxxxxxxx",
            credential="xxxxxxxxxxxxxxxx")
])
```
Naturalmente, esta configuración debe usarse tanto en el emisor como en el receptor.

La transmisión via WebRTC puede ser también adecuada para otros flujos de datos para los que no es grave la pérdida de algunos, a cambio de tener mayor fluidez. Ese puede ser el caso de los datos de telemetría procedentes del dron. Los paquetes de telemetría pueden llegar con alta frecuencia. No es grave perder un paquete de telemetría porque no tardará en llegar el siguiente con datos actualizados.
La transferencia de datos por WebRTC, como por ejemplo los datos de telemetría, puede realizarse abriendo un *Channel*. Queda como ejercicio averiguar cómo usar el mecanismo y preparar un ejemplo demostrartivo.





