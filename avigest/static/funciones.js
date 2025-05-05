//SCRIPT PARA LA BARRA LATERAL
document.addEventListener("DOMContentLoaded", function () {
    const menuBtn = document.querySelector(".menu-btn");
    const sidebar = document.querySelector(".sidebar");
    const content = document.querySelector(".content");

    function ajustarContenido() {
        if (window.innerWidth >= 769) {
            sidebar.classList.add("active"); // Mostrar la barra lateral en pantallas grandes
            content.classList.add("shifted"); // Ajustar el contenido
        } else {
            sidebar.classList.remove("active"); // Ocultar la barra lateral en pantallas pequeñas
            content.classList.remove("shifted"); // Asegurar que el contenido no tenga margen
        }
    }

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