const form = document.querySelector("#form-login");

form.addEventListener("submit", (evento) => {
  evento.preventDefault();

  sessionStorage.setItem("alforria.autenticado", "1");
  sessionStorage.setItem(
    "alforria.usuario",
    document.querySelector("#usuario").value,
  );

  // replace evita voltar para o login pelo botão "voltar"
  location.replace("./");
});
