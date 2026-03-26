import './KeyboardHelp.css';

interface Props {
  onClose: () => void;
}

const shortcuts = [
  { key: 'S', description: 'Open search' },
  { key: 'Esc', description: 'Close dialogs/search' },
  { key: '?', description: 'Show this help' },
  { key: '1', description: 'Go to Dashboard' },
  { key: '2', description: 'Go to Chart & News' },
  { key: '3', description: 'Go to Opportunities' },
  { key: '4', description: 'Go to Portfolio' },
  { key: 'R', description: 'Refresh data (on Dashboard)' },
];

export default function KeyboardHelp({ onClose }: Props) {
  return (
    <div className="keyboard-help-overlay" onClick={onClose}>
      <div className="keyboard-help" onClick={(e) => e.stopPropagation()}>
        <div className="help-header">
          <h3>Keyboard Shortcuts</h3>
          <button className="close-btn" onClick={onClose}>&times;</button>
        </div>
        <div className="shortcuts-list">
          {shortcuts.map((shortcut) => (
            <div key={shortcut.key} className="shortcut-item">
              <kbd className="shortcut-key">{shortcut.key}</kbd>
              <span className="shortcut-desc">{shortcut.description}</span>
            </div>
          ))}
        </div>
        <div className="help-footer">
          Press <kbd>?</kbd> to toggle this help
        </div>
      </div>
    </div>
  );
}
