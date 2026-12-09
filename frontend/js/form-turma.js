import { API_BASE, postJSON } from "./api.js";

const DIAS = [
    { dia: 2, nome: "Seg" },
    { dia: 3, nome: "Ter" },
    { dia: 4, nome: "Qua" },
    { dia: 5, nome: "Qui" },
    { dia: 6, nome: "Sex" },
    { dia: 7, nome: "Sab" },
];
    
const HORAS = [
    { hora: 1, nome: "07:45" },
    { hora: 2, nome: "08:35" },
    { hora: 3, nome: "09:40" },
    { hora: 4, nome: "10:30" },
    { hora: 5, nome: "11:20" },
    { hora: 6, nome: "13:30" },
    { hora: 7, nome: "14:20" },
    { hora: 8, nome: "15:20" },
    { hora: 9, nome: "16:10" },
    { hora: 10, nome: "17:00" },
    { hora: 11, nome: "17:50" },
    { hora: 12, nome: "18:40" },
    { hora: 13, nome: "19:30" },
    { hora: 14, nome: "20:20" },
    { hora: 15, nome: "21:20" },
    { hora: 16, nome: "22:10" },
];

const form = document.getElementById("formulario-turma")
const tabela = document.getElementById("horarios");

function montarTabela() {
    const cabecalho = `<tr><th></th>${DIAS.map((d) => `<th>${d.nome}</th>`).join("")} </tr>`;
    const linhas = HORAS.map((h) => {
        const celulas = DIAS.map((d) =>
            `<td><input type="checkbox" name="horario" value="${d.dia}-${h.hora}" aria-label="${d.nome} ${h.nome}"></td>`
        ).join("");
        return `<tr><th>${h.nome}</th>${celulas}</tr>`;
    }).join("");
    tabela.innerHTML = cabecalho + linhas;
}

form.addEventListener("submit", async (evento) =>{
    evento.preventDefault();

    const dados = new FormData(form);
    const horarios = dados.getAll("horario").map((valor) => {
        const [dia, hora] = valor.split("-").map(Number);
        return { dia, hora };
    })
    const corpo = {
        codigo_disciplina: dados.get("codigo-disc"),
        numero_turma: dados.get("num-turma"),
        semestre: Number(dados.get("semestre")),
        horarios: horarios,
        ch: horarios.length,
    };

    try {
        const turma = await postJSON("/turmas",corpo);
        console.log("Turma criada:", turma);
        form.reset();
    } catch (erro) {
        alert(erro.message);
    }
});

montarTabela();