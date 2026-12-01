import {
  JupyterFrontEnd,
  JupyterFrontEndPlugin
} from '@jupyterlab/application';
import { IThemeManager } from '@jupyterlab/apputils';

const NAME = 'jupyterlab-redis-theme';

/**
 * Redis themes are an override layer: each one first loads JupyterLab's
 * built-in theme (which defines every --jp-* variable), then our stylesheet,
 * whose rules are scoped by body[data-jp-theme-name='Redis ...'].
 */
const plugin: JupyterFrontEndPlugin<void> = {
  id: `${NAME}:plugin`,
  description: 'Redis-branded Light and Dark themes.',
  requires: [IThemeManager],
  autoStart: true,
  activate: (app: JupyterFrontEnd, manager: IThemeManager) => {
    const overrides = `${NAME}/index.css`;

    const register = (name: string, isLight: boolean, base: string): void => {
      manager.register({
        name,
        isLight,
        load: async () => {
          await manager.loadCSS(base);
          await manager.loadCSS(overrides);
        },
        unload: () => Promise.resolve(undefined)
      });
    };

    register(
      'Redis Light',
      true,
      '@jupyterlab/theme-light-extension/index.css'
    );
    register(
      'Redis Dark',
      false,
      '@jupyterlab/theme-dark-extension/index.css'
    );
  }
};

export default plugin;
