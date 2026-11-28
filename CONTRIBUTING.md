# Contributing to FilmStruck

Thank you for your interest in contributing to FilmStruck!

## Development Setup

### Prerequisites

- [.NET 9.0 SDK](https://dotnet.microsoft.com/download/dotnet/9.0)
- A TMDB API key from [themoviedb.org](https://www.themoviedb.org/settings/api) for commands that look up film metadata (not required for `filmstruck add --no-tmdb`)

### Getting Started

1. Clone the repository:
   ```bash
   git clone https://github.com/shreshthkhilani/filmstruck.git
   cd filmstruck
   ```

2. Set your TMDB API key if you plan to use TMDB-backed commands:
   ```bash
   export TMDB_API_KEY="your-api-key"
   ```

3. Run commands directly (without installing):
   ```bash
   cd src/FilmStruck.Cli
   dotnet run -- build
   dotnet run -- add
   ```

### Installing Locally

To test as a global tool:

```bash
make reinstall
```

Or manually:
```bash
cd src/FilmStruck.Cli
dotnet pack
dotnet tool install --global --add-source ./nupkg FilmStruck.Cli
```

### Development Commands

```bash
make build      # Build the CLI
make test       # Run unit, integration, and skill tests
make skill-test # Test the logging skill launcher and offline scratch workflow
make clean      # Clean build artifacts
make reinstall  # Reinstall CLI globally
make release VERSION=1.3.0  # Prepare a new release
make help       # Show all commands
```

## Project Structure

```
filmstruck/
├── src/
│   └── FilmStruck.Cli/
│       ├── Commands/           # CLI command implementations
│       ├── Services/           # Business logic
│       ├── Templates/          # HTML/CSS/JS templates (embedded)
│       ├── Resources/          # Init templates (embedded)
│       └── Program.cs          # Entry point
├── .github/
│   └── workflows/
│       └── publish.yml         # Publishes to NuGet
├── docs/                       # Documentation
└── README.md
```

## Key Files

### Commands

- `InitCommand.cs` - Bootstraps new repositories
- `AddCommand.cs` - Interactive film entry with TMDB search
- `EnrichCommand.cs` - Adds TMDB IDs to existing entries
- `BuildCommand.cs` - Generates the static site
- `CalculateCommand.cs` - Computes statistics

### Services

- `ConfigService.cs` - Loads/saves `filmstruck.json`
- `CsvService.cs` - Reads/writes CSV data files
- `TmdbService.cs` - TMDB API integration
- `SiteGeneratorService.cs` - HTML generation from templates

### Templates

Templates are embedded resources that get compiled into the DLL:

- `index.html` - Page structure with placeholders
- `styles.css` - Site styling
- `app.js` - Client-side interactivity

Placeholders:
- `{{USERNAME}}` - User's configured username
- `{{STYLES}}` - CSS content
- `{{FILMS_DATA}}` - JSON array of films
- `{{COMPANIONS_DATA}}` - JSON array of companions
- `{{APP_JS}}` - JavaScript content

## Making Changes

### Adding a New Command

1. Create `src/FilmStruck.Cli/Commands/YourCommand.cs`
2. Implement `Command<YourCommand.Settings>` or `AsyncCommand<...>`
3. Register in `Program.cs`:
   ```csharp
   config.AddCommand<YourCommand>("yourcommand")
       .WithDescription("Description here");
   ```
4. **Add integration tests** in `scripts/test.sh` (see Testing section)

### Modifying the Site Output

1. Edit files in `src/FilmStruck.Cli/Templates/`
2. Run `dotnet run -- build` to test
3. Open `index.html` in a browser

### Adding Configuration Options

1. Add property to `FilmStruckConfig` class in `ConfigService.cs`
2. Use the config in relevant commands/services

## Code Style

- Use C# 12 features where appropriate
- Follow existing patterns in the codebase
- Keep commands focused on orchestration, put logic in services

## Testing

Run the integration test suite:

```bash
make test
```

The test suite:
- Dynamically creates a test site with sample data
- Runs `enrich`, `calculate`, `add`, and `build` commands
- Validates expected outputs (files created, data updated)
- Cleans up automatically

The footer rendering tests run when Node.js 20 or later is available.

Tests requiring TMDB API access are skipped if `TMDB_API_KEY` is not set. To run the full suite:

```bash
export TMDB_API_KEY="your-api-key"
make test
```

`make test` also runs the logging skill checks in `tests/skills` using Python 3's
standard library. `make skill-test` builds the CLI and runs those checks alone,
using disposable repositories and no TMDB requests. It verifies argument and
environment forwarding, failure handling, and sequential offline adds followed
by calculation/build while preserving cached metadata. User poster decisions
and browser image/order QA remain part of the skill's logging workflow.

### Adding Integration Tests

**All new commands must have integration tests.** When adding a command:

1. Add a test section in `scripts/test.sh`
2. Test both success and expected outputs
3. Use non-interactive flags for CI compatibility
4. Verify file changes where applicable

## Submitting Changes

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test locally
5. Submit a pull request

## Releasing to NuGet

### First-Time Setup

1. **Get a NuGet API key:**
   - Go to [nuget.org/account/apikeys](https://www.nuget.org/account/apikeys)
   - Create a new API key with "Push" scope for "FilmStruck.Cli" package
   - Copy the key (you won't see it again)

2. **Add the secret to GitHub:**
   - Go to your repo's Settings > Secrets and variables > Actions
   - Click "New repository secret"
   - Name: `NUGET_API_KEY`
   - Value: paste your NuGet API key

### Publishing a Release

Releases are generated automatically when a pull request is merged into `main`.
Before merging, apply exactly one version label when the change requires a
non-default bump:

- `major` for breaking changes (for example, `1.4.1` to `2.0.0`)
- `minor` for backward-compatible features (for example, `1.4.1` to `1.5.0`)
- `patch` for fixes and documentation (for example, `1.4.1` to `1.4.2`)

If none of these labels is present, the workflow defaults to a patch release.
When multiple version labels are present, `major` takes precedence over `minor`,
and `minor` takes precedence over `patch`.

After the merge, `.github/workflows/publish.yml` will:

1. Run the full CI workflow.
2. Read the version label from the merged pull request.
3. Calculate the next version from the latest `v*` Git tag.
4. Pack and publish `FilmStruck.Cli` to NuGet.org.
5. Create the matching GitHub tag and release.

Do not edit the project version or create a tag manually for the normal release
flow. Verify that the publish workflow succeeds and that the new package version
is available on NuGet before updating or redeploying downstream sites.

The workflow can also be started manually from GitHub Actions. Manual runs ask
for an explicit `patch`, `minor`, or `major` bump.

### Manual Publishing (Alternative)

If you need to publish manually:

```bash
cd src/FilmStruck.Cli
dotnet pack --configuration Release -p:Version=1.0.1
dotnet nuget push ./nupkg/FilmStruck.Cli.1.0.1.nupkg \
  --api-key YOUR_API_KEY \
  --source https://api.nuget.org/v3/index.json
```

## Questions?

Open an issue on GitHub if you have questions or need help.
