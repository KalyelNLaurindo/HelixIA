# 🚀 Guia de Configuração Git - HelixIA

## ✅ Status Atual

O repositório Git já está configurado e pronto para uso!

- ✅ Repositório inicializado
- ✅ `.gitignore` configurado
- ✅ Primeiro commit realizado
- ✅ Configuração de usuário definida

## 📋 Comandos Básicos para Iniciantes

### Ver status dos arquivos
```bash
git status
```

### Adicionar arquivos modificados
```bash
# Adicionar arquivo específico
git add nome_do_arquivo.py

# Adicionar todos os arquivos
git add .
```

### Fazer commit (salvar alterações)
```bash
git commit -m "📝 Descrição das alterações"
```

### Ver histórico de commits
```bash
# Resumido
git log --oneline

# Detalhado
git log

# Com gráfico
git log --graph --oneline --all
```

### Ver diferenças (o que mudou)
```bash
# Ver mudanças não commitadas
git diff

# Ver mudanças de um arquivo específico
git diff nome_do_arquivo.py
```

## 🎨 Convenção de Emojis para Commits

Use estes emojis no início das mensagens de commit:

- 🎉 `:tada:` - Commit inicial
- ✨ `:sparkles:` - Nova funcionalidade
- 🐛 `:bug:` - Correção de bug
- 📝 `:memo:` - Documentação
- 🚀 `:rocket:` - Performance
- ♻️ `:recycle:` - Refatoração
- 🎨 `:art:` - Melhorias de código/estrutura
- 🔧 `:wrench:` - Arquivos de configuração
- ✅ `:white_check_mark:` - Testes
- 🔒 `:lock:` - Segurança
- ⬆️ `:arrow_up:` - Atualização de dependências
- ⬇️ `:arrow_down:` - Downgrade de dependências
- 🔥 `:fire:` - Remoção de código/arquivos

### Exemplos:
```bash
git commit -m "✨ Adiciona endpoint de listagem de modelos"
git commit -m "🐛 Corrige erro no processamento de dados"
git commit -m "📝 Atualiza README com instruções de instalação"
git commit -m "♻️ Refatora lógica do Loopmaster"
```

## 🌿 Trabalhando com Branches (Ramificações)

### Criar nova branch
```bash
git branch nome-da-feature
```

### Mudar para uma branch
```bash
git checkout nome-da-feature

# Ou criar e mudar ao mesmo tempo
git checkout -b nome-da-feature
```

### Ver todas as branches
```bash
git branch
```

### Voltar para a branch principal
```bash
git checkout master
# ou
git checkout main
```

### Mesclar uma branch na atual
```bash
git merge nome-da-feature
```

## 🔄 Sincronizando com Repositório Remoto (GitHub/GitLab)

### Adicionar repositório remoto
```bash
git remote add origin https://github.com/seu-usuario/HelixIA.git
```

### Enviar commits para o remoto
```bash
git push origin master
```

### Baixar alterações do remoto
```bash
git pull origin master
```

### Ver repositórios remotos configurados
```bash
git remote -v
```

## 🆘 Comandos Úteis de Emergência

### Desfazer último commit (mantém alterações)
```bash
git reset --soft HEAD~1
```

### Desfazer alterações em um arquivo
```bash
git checkout -- nome_do_arquivo.py
```

### Ver quem modificou cada linha
```bash
git blame nome_do_arquivo.py
```

### Salvar trabalho temporariamente
```bash
# Guardar alterações
git stash

# Recuperar alterações
git stash pop
```

## 📊 Configurações Recomendadas

### Configurar editor padrão
```bash
git config --global core.editor "code --wait"  # VS Code
```

### Configurar cores
```bash
git config --global color.ui auto
```

### Ver todas as configurações
```bash
git config --list
```

## 🎯 Workflow Recomendado

1. **Antes de começar a trabalhar:**
   ```bash
   git status
   git pull origin master
   ```

2. **Durante o desenvolvimento:**
   ```bash
   # Faça suas alterações
   git add .
   git commit -m "✨ Descrição clara"
   ```

3. **Ao finalizar:**
   ```bash
   git push origin master
   ```

## 📚 Recursos para Aprender Mais

- [Git - Guia Prático](https://rogerdudler.github.io/git-guide/index.pt_BR.html)
- [GitHub Learning Lab](https://lab.github.com/)
- [Visualizing Git](https://git-school.github.io/visualizing-git/)

---

**Dica:** Use `git status` frequentemente para saber o estado do seu repositório!
