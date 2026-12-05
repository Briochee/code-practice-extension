import { createHash } from 'node:crypto';
import * as vscode from 'vscode';

const languages = [
	{ id: 'python', label: 'Python', starter: 'starter/python/solution.py' },
	{ id: 'javascript', label: 'JavaScript', starter: 'starter/javascript/solution.cjs' },
] as const;

type ProblemManifest = {
	title?: unknown;
	profiles?: Partial<Record<(typeof languages)[number]['id'], { starter?: unknown }>>;
};

async function readManifest(uri: vscode.Uri): Promise<ProblemManifest> {
	const contents = await vscode.workspace.fs.readFile(uri);
	return JSON.parse(Buffer.from(contents).toString('utf8'));
}

async function fileExists(uri: vscode.Uri): Promise<boolean> {
	try {
		await vscode.workspace.fs.stat(uri);
		return true;
	} catch (error) {
		if (error instanceof vscode.FileSystemError && error.code === 'FileNotFound') {
			return false;
		}
		throw error;
	}
}

export function activate(context: vscode.ExtensionContext) {
	const pattern = 'problems/*/problem.json';
	const changed = new vscode.EventEmitter<void>();
	const watcher = vscode.workspace.createFileSystemWatcher(pattern);

	const provider: vscode.TreeDataProvider<vscode.TreeItem> = {
		onDidChangeTreeData: changed.event,
		getTreeItem: item => item,
		async getChildren() {
			const manifests = await vscode.workspace.findFiles(pattern);

			return Promise.all(manifests.map(async uri => {
				const folder = vscode.Uri.joinPath(uri, '..');
				const folderName = folder.path.split('/').pop()!;
				const item = new vscode.TreeItem(folderName);

				try {
					const manifest = await readManifest(uri);

					if (typeof manifest?.title !== 'string' || !manifest.title.trim()) {
						throw new Error('A problem title is required');
					}

					item.label = manifest.title;
					item.command = {
						command: 'practice.openProblem',
						title: 'Open Problem',
						arguments: [folder, folderName],
					};
				} catch {
					item.description = 'Check problem.json';
				}

				return item;
			}));
		},
	};

	context.subscriptions.push(
		changed,
		watcher,
		watcher.onDidCreate(() => changed.fire()),
		watcher.onDidChange(() => changed.fire()),
		watcher.onDidDelete(() => changed.fire()),
		vscode.window.registerTreeDataProvider('practice.problems', provider),
		vscode.commands.registerCommand(
			'practice.openProblem',
			async (folder: vscode.Uri, folderName: string) => {
				const workspace = vscode.workspace.getWorkspaceFolder(folder);
				if (!workspace) {
					return;
				}

				const manifest = await readManifest(vscode.Uri.joinPath(folder, 'problem.json'));
				const profiles = manifest.profiles;
				const choices = profiles
					? languages.filter(language => Object.hasOwn(profiles, language.id))
					: [languages[0]];
				if (choices.length === 0) {
					throw new Error('This problem needs a Python or JavaScript profile in problem.json.');
				}
				const language = choices.length === 1 ? choices[0] : await vscode.window.showQuickPick(choices, {
					placeHolder: 'Choose a solution language',
				});
				if (!language) {
					return;
				}

				const starter = profiles?.[language.id]?.starter ?? language.starter;
				const starterParts = typeof starter === 'string' ? starter.split('/') : [];
				if (starterParts.length < 3 || starterParts[0] !== 'starter' || starterParts[1] !== language.id ||
					starterParts.some(part => !/^[\w-][\w.-]*$/.test(part) || part.endsWith('.'))) {
					throw new Error(`The ${language.label} starter must be inside starter/${language.id}/.`);
				}
				const solutionFilename = starterParts[starterParts.length - 1];

				const storage = context.storageUri;
				if (!storage || storage.scheme !== 'file') {
					throw new Error('Local solution storage is unavailable. Open the workspace in desktop VS Code.');
				}

				// Distinguish folders that contain the same problem name in a multi-folder workspace.
				const workspaceKey = createHash('sha256').update(workspace.uri.toString()).digest('base64url');
				const solutionDir = vscode.Uri.joinPath(
					storage, 'solutions', workspaceKey, folderName, language.id,
				);
				const solution = vscode.Uri.joinPath(solutionDir, solutionFilename);
				if (!(await fileExists(solution))) {
					await vscode.workspace.fs.createDirectory(solutionDir);
					const legacySolution = vscode.Uri.joinPath(
						workspace.uri, 'solutions', folderName, language.id, solutionFilename,
					);
					const initialSolution = await fileExists(legacySolution)
						? legacySolution
						: vscode.Uri.joinPath(folder, ...starterParts);
					try {
						await vscode.workspace.fs.copy(initialSolution, solution, { overwrite: false });
					} catch (error) {
						if (!(error instanceof vscode.FileSystemError) || error.code !== 'FileExists') {
							throw error;
						}
					}
				}

				await vscode.window.showTextDocument(solution, { preview: false });
				await vscode.commands.executeCommand(
					'markdown.showPreviewToSide',
					vscode.Uri.joinPath(folder, 'README.md'),
				);
			},
		),
	);
}