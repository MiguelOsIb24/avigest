// SCRIPT PARA LA BARRA LATERAL
document.addEventListener("DOMContentLoaded", function () {
    // Selección de elementos del DOM
    const menuBtn = document.querySelector(".menu-btn");
    const sidebar = document.querySelector(".sidebar");
    const content = document.querySelector(".content");

    // Función para ajustar el diseño según el tamaño de la pantalla
    function ajustarContenido() {
        if (window.innerWidth >= 769) {
            // Mostrar la barra lateral en pantallas grandes
            sidebar.classList.add("active");
            content.classList.add("shifted"); // Ajustar el contenido
        } else {
            // Ocultar la barra lateral en pantallas pequeñas
            sidebar.classList.remove("active");
            content.classList.remove("shifted"); // Asegurar que el contenido no tenga margen
        }
    }

    // Evento para alternar la visibilidad de la barra lateral
    menuBtn.addEventListener("click", function () {
        sidebar.classList.toggle("active");
        if (window.innerWidth >= 769) {
            content.classList.toggle("shifted");
        }
    });

    // Ajustar el diseño al redimensionar la pantalla
    window.addEventListener("resize", ajustarContenido);

    // Ejecutar la función al cargar la página
    ajustarContenido();
});