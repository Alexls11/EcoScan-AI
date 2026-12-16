'use strict';
// Presentation only. The API supplies the authoritative order and membership.
const labels = {
 'Battery':['Batería','Almacena energía para alimentar un dispositivo.','M5 6h14v16H5zM9 3h6M9 11h6m-3-3v6m-3 4h6'],
 'Blood Pressure Monitor':['Tensiómetro','Mide la presión arterial mediante un brazalete y un sensor.','M3 3h16v18H3zM6 6h10v8H6zM9 18h2m8-6q4 0 3 7M7 10h2l1-2 2 4 1-2h2'],
 'Cable':['Cable','Conecta equipos para transmitir datos, energía o señales.','M5 2v4m4-4v4M3 6h8v5H3zM7 11v5a5 5 0 0 0 10 0v-3m-3-5h6v5h-6zM16 8V4h2v4'],
 'Capacitor':['Condensador','Acumula carga eléctrica en un circuito.','M2 12h7m0-7v14m6-14v14m0-7h7'],
 'Charger Adaptor':['Cargador o adaptador','Convierte la energía de la red para alimentar o cargar un equipo.','M8 2v5m8-5v5M5 7h14v8q0 3-3 3H8q-3 0-3-3zM12 18v4m1-12-3 3h4l-3 3'],
 'Digital Oscilloscope':['Osciloscopio digital','Representa las variaciones de una señal eléctrica en el tiempo.','M2 4h20v16H2zM16 4v16M5 13h3V9h3v4h2m6-5v1m0 5v1'],
 'Diode':['Diodo','Permite el paso de corriente principalmente en un sentido.','M2 12h5m0-6 10 6-10 6zM17 6v12m0-6h5'],
 'Flashdrive':['Memoria USB','Unidad portátil de almacenamiento con conector USB.','M8 8V2h8v6M6 8h12v11q0 3-3 3H9q-3 0-3-3zM10 5v1m4-1v1m-3 12h2'],
 'Headphone':['Audífonos','Convierten una señal de audio en sonido para escucha individual.','M3 15v-4a9 9 0 0 1 18 0v5M3 14h5v7H5q-2 0-2-2zM16 14h5v5q0 2-2 2h-3z'],
 'IC':['Circuito integrado','Reúne múltiples elementos electrónicos en un chip.','M5 5h14v14H5zM9 9h6v6H9zM9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m-3 6h3m14-6h3m-3 6h3'],
 'Keyboard':['Teclado','Introduce caracteres y comandos mediante un conjunto de teclas.','M1 5h22v14H1zM5 9h.2m3.3 0h.2m3.3 0h.2m3.3 0h.2m3.3 0h.2M5 12h.2m3.3 0h.2m3.3 0h.2m3.3 0h.2m3.3 0h.2M8 15h8'],
 'LED':['Diodo emisor de luz','Emite luz al circular corriente por el semiconductor.','M6 15V8a5 5 0 0 1 10 0v7m-12 0h14m-9 0v7m5-7v5M19 5l2-2m-2 6 3-1'],
 'Laptop':['Computadora portátil','Integra pantalla, teclado y unidad de procesamiento en un solo equipo.','M4 17V4h16v13M2 17h20l-2 3H4z'],
 'Light Bulb':['Bombilla','Convierte energía eléctrica en luz para iluminación.','M9 17c0-4-4-4-4-9a7 7 0 1 1 14 0c0 5-4 5-4 9zM9 20h6m-4 2h2'],
 'Mobile':['Teléfono móvil','Dispositivo portátil de comunicación y procesamiento de datos.','M7 2h10q2 0 2 2v16q0 2-2 2H7q-2 0-2-2V4q0-2 2-2zM10 5h4m-3 14h2'],
 'Mouse':['Ratón','Controla el puntero de una computadora mediante sensores y botones.','M5 9a7 7 0 0 1 14 0v6a7 7 0 0 1-14 0zM12 2v8m-7 0h14'],
 'PCB':['Placa de circuito impreso','Sostiene y conecta componentes mediante pistas conductoras.','M3 3h18v18H3zM7 7h6v6H7zM13 9h4V3M3 17h6v-4m5 4h3v-4h4'],
 'Photovoltaic Panel':['Panel fotovoltaico','Genera electricidad a partir de la luz solar.','M5 4h14l3 13H2zM10 4 9 17m5-13 1 13M4 10h16m-8 7v4m-5 0h10'],
 'Remote':['Control remoto','Envía órdenes inalámbricas a otros equipos.','M6 3h12v18H6zM9 7h1m4 0h1M9 11h1m4 0h1m-6 5h6'],
 'Resistor':['Resistencia','Limita la corriente y permite dividir la tensión.','M1 12h4l2-5 3 10 4-10 3 10 2-5h4'],
 'Smoke Detector':['Detector de humo','Detecta partículas de humo y activa una alarma.','M2 8q10-7 20 0v5q-10 9-20 0zM2 8q10 8 20 0M9 7h6m-6 8h6'],
 'Transistor':['Transistor','Amplifica señales eléctricas o funciona como interruptor.','M5 13V8a7 6 0 0 1 14 0v5zM7 13v9m5-9v9m5-9v9M9 8h6'],
 'Variable Resistor':['Resistencia variable','Permite ajustar la resistencia en un circuito.','M2 12h4m12 0h4M6 8h12v8H6zM4 21 20 3m-5 0h5v5']
};
const icons={
 crop:'M6 2v14a2 2 0 0 0 2 2h14M2 6h14a2 2 0 0 1 2 2v14',
 alert:'M12 3 2 21h20L12 3zm0 6v5m0 3v.5',
 chip:labels.IC[2],camera:'M3 7h4l2-3h6l2 3h4v13H3zM16 13a4 4 0 1 1-8 0 4 4 0 1 1 8 0',
 grid:'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
 scan:'M3 9V5q0-2 2-2h4m6 0h4q2 0 2 2v4M3 15v4q0 2 2 2h4m6 0h4q2 0 2-2v-4M7 12h10',
 chart:'M3 3v18h18M8 16v-5m5 5V5m5 11V8',
 target:'M21 12a9 9 0 1 1-9-9m5 9a5 5 0 1 1-5-5m0 5 9-9m-4 0v4h4',
 image:'M3 3h18v18H3zM3 17l6-6 4 4 3-3 5 5M17 8a1 1 0 1 1-2 0 1 1 0 1 1 2 0',
 upload:'M12 16V3m-6 6 6-6 6 6M4 15v6h16v-6',power:'M12 2v10M6 5a9 9 0 1 0 12 0',
 lock:'M5 10h14v11H5zM8 10V7a4 4 0 0 1 8 0v3m-4 4v3',arrow:'M4 12h16m-6-6 6 6-6 6',
 search:'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0m-2 5 6 6',
 trash:'M3 6h18M6 6l1 15h10l1-15M9 6V3h6v3m-5 4v7m4-7v7'
};
function svg(path){
 return '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="'+path+'"/></svg>';
}
