//SCRIPT PARA LA BARRA LATERAL
document.addEventListener("DOMContentLoaded", function () {
    const menuBtn = document.querySelector(".menu-btn");
    const sidebar = document.querySelector(".sidebar");
    const content = document.querySelector(".content");

    function ajustarContenido() {
        if (window.innerWidth >= 769) {
            sidebar.classList.remove("active");
            content.style.marginLeft = "250px"; // Asegura que el contenido tenga espacio
        } else if (!sidebar.classList.contains("active")) {
            content.style.marginLeft = "0"; // Si está oculto en móvil, no deja espacio
        }
    }

    menuBtn.addEventListener("click", function () {
        sidebar.classList.toggle("active");

        if (sidebar.classList.contains("active")) {
            content.style.marginLeft = "250px";
        } else {
            content.style.marginLeft = "0";
        }
    });

    // Evento para ajustar el diseño cuando se redimensiona la pantalla
    window.addEventListener("resize", ajustarContenido);

    // Ejecutar la función al cargar la página
    ajustarContenido();
});