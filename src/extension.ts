import * as vscode from 'vscode';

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
					const contents = await vscode.workspace.fs.readFile(uri);
					const manifest = JSON.parse(Buffer.from(contents).toString('utf8'));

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

				const solutionDir = vscode.Uri.joinPath(
					workspace.uri, 'solutions', folderName, 'python',
				);
				const solution = vscode.Uri.joinPath(solutionDir, 'solution.py');
				await vscode.workspace.fs.createDirectory(solutionDir);

				try {
					await vscode.workspace.fs.copy(
						vscode.Uri.joinPath(folder, 'starter', 'python', 'solution.py'),
						solution,
						{ overwrite: false },
					);
				} catch (error) {
					if (!(error instanceof vscode.FileSystemError) ||
						error.code !== 'FileExists') {
						throw error;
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