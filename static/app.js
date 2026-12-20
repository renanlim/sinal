const form = document.querySelector('#perfil');
const painel = document.querySelector('aside');
const resultado = document.querySelector('#resultado');
const orientacao = document.querySelector('#orientacao');
const exemplos = {a: [0, 1, 38, 71, 5, 8], b: [1, 2, 36, 44, 34, 9]};
let versao = 0;

function limparResultado() {
  versao++;
  painel.classList.remove('alerta');
  resultado.textContent = 'Aguardando dados';
  orientacao.textContent = 'Preencha os campos ou escolha um exemplo e clique em Classificar perfil.';
  form.querySelector('.ativo')?.classList.remove('ativo');
}

form.addEventListener('input', limparResultado);
form.addEventListener('reset', limparResultado);
for (const [id, valores] of Object.entries(exemplos)) {
  const botao = document.getElementById(id);
  botao.onclick = () => {
    limparResultado();
    botao.classList.add('ativo');
    form.querySelectorAll('[name]').forEach((campo, i) => campo.value = valores[i]);
  };
}

form.onsubmit = async (evento) => {
  evento.preventDefault();
  const atual = ++versao;
  const dados = {};
  for (const [campo, valor] of new FormData(form)) dados[campo] = Number(valor);
  try {
    const resposta = await fetch('/prever', {
      method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(dados)
    });
    const retorno = await resposta.json();
    if (atual !== versao) return;
    if (!resposta.ok) throw new Error(retorno.erro);
    painel.classList.toggle('alerta', retorno.classe === 1);
    resultado.textContent = retorno.resultado;
    orientacao.textContent = retorno.classe === 1
      ? 'Classe 1 · Priorize a revisão do atendimento pela equipe de retenção.'
      : 'Classe 0 · Mantenha o acompanhamento habitual do cliente.';
    if (window.innerWidth <= 800) painel.scrollIntoView({behavior: 'smooth'});
  } catch (erro) {
    if (atual !== versao) return;
    resultado.textContent = 'Falha na consulta';
    orientacao.textContent = erro.message || 'Verifique o servidor e tente novamente.';
  }
};
