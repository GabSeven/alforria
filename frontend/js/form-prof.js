import { API_BASE, postJSON } from "./api.js";

const form = document.getElementById("formulario-professor")

form.addEventListener("submit", async (evento) =>{
    evento.preventDefault();

    const dados = new FormData(form);
    
    const corpo = {
        matricula: dados.get("matricula"),
        nome_completo: dados.get("nome"),
        temporario: dados.get("temporario") !== null,
    };

    try {
        const professor = await postJSON("/professores",corpo);
        console.log("Professor criado", professor);
        form.reset();
    } catch (erro) {
        alert(erro.message);
    }
});
