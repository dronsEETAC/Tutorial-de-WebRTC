# Tutorial de WebRTC   

## Introducción   

La transmisión de video es una de las funcionalidades principales en muchas aplicaciones de los drones. El caso particular de la trasmisión del stream de video a través de internet es particularmente importante porque permite a personas que están físicamente lejos ver las imágenes en tiempo real. Existen varias tecnologías que permiten implementar esta funcionalidad. En este tutorial vamos a aprender cómo funciona WebRTC.
WebRTC (Web Real-Time Communication) es una tecnología que permite transmitir audio, vídeo y datos en tiempo real a través de internes con muy poca latencia. A groso modo el funcionamiento es el siguiente:
El emisor y el receptor intercambian información sobre sus ubicaciones en internet (por ejemplo, sus IP). A ese proceso le llamamos señalización.
Una vez se han puesto de acuerdo entonces se establece un flujo de datos (por ejemplo, frames de video) usando UDP. 
Como es bien sabido, el protocolo UDP no se ocupa de recuperar paquetes perdidos (como sí que hace TCP). A cambio, permite una mayor fluidez en al tráfico de datos, lo cual es ideal para transmisión de video, puesto que la pérdida de algún frame no es grave y una pobre fluidez si que lo es.
Para el estudio de WebRTC vamos a considerar a continuación 4 escenarios de complejidad creciente. 
