# ShyamLang CLI

## Commands

```powershell
shyam hello.shyam
shyam run hello.shyam
shyam check hello.shyam
shyam init my-project
shyam --version
shyam --help
```

If the installed console script is unavailable, use:

```powershell
python -m shyamlang hello.shyam
```

Exit codes:

- `0`: success
- `1`: file or ShyamLang runtime error
- `2`: invalid command-line arguments
