# ABOUTME: In-Fusion check of where Counterbore Bridging puts its button: starts and stops the add-in's code under a
# ABOUTME: command id of its own, as shipped and with other settings in config.json, and logs PASS/FAIL lines.
import contextlib
import importlib
import importlib.machinery
import importlib.util
import json
import os
import shutil
import sys
import tempfile
import time
import traceback
from xml.etree import ElementTree

import adsk
import adsk.core

TAG = 'CounterboreBridgingButtonTest'
ADDIN_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
PACKAGE = 'counterborebridging_under_test'
BUTTON_ID = TAG + '_button'
OWN_PANEL = TAG + '_panel'
OWN_PANEL_CONFIG = json.dumps({'use_custom_panel': True, 'panel_id': OWN_PANEL, 'panel_name': 'TEST'})

_results = []


def check(condition, label):
    _results.append((bool(condition), label))


def report(app):
    failures = [label for ok, label in _results if not ok]
    for ok, label in _results:
        app.log('[{}] {} {}'.format(TAG, 'PASS' if ok else 'FAIL', label))
    app.log('[{}] ==== {} passed, {} failed ===='.format(TAG, len(_results) - len(failures), len(failures)))
    _results.clear()


def addin_with_config(folder, text):
    """A copy of the add-in in folder, with text as its config.json."""
    os.makedirs(folder)
    shutil.copy(os.path.join(ADDIN_DIR, 'config.py'), folder)
    for name in ('commands', 'lib'):
        shutil.copytree(os.path.join(ADDIN_DIR, name), os.path.join(folder, name),
                        ignore=shutil.ignore_patterns('__pycache__'))
    with open(os.path.join(folder, 'config.json'), 'w') as file:
        file.write(text)
    return folder


def load_command(folder):
    """Imports the add-in's command in folder fresh, with a command id that a running copy doesn't use."""
    for key in [k for k in sys.modules if k == PACKAGE or k.startswith(PACKAGE + '.')]:
        del sys.modules[key]
    spec = importlib.machinery.ModuleSpec(PACKAGE, None, is_package=True)
    spec.submodule_search_locations = [folder]
    sys.modules[PACKAGE] = importlib.util.module_from_spec(spec)
    entry = importlib.import_module(PACKAGE + '.commands.counterboreBridgingDialog.entry')
    entry.CMD_ID = BUTTON_ID
    return entry


def solid_tab_panels(app):
    """The panels on the design workspace's Solid tab. The tab's own list can't be walked: it can keep an invalid slot
    after a panel was removed."""
    workspace = app.userInterface.workspaces.itemById('FusionSolidEnvironment')
    on_tab = workspace.toolbarTabs.itemById('SolidTab').toolbarPanels
    return [panel for panel in workspace.toolbarPanels if on_tab.itemById(panel.id)]


def controls_on_solid_tab(app):
    return {panel.id: [control.id for control in panel.controls] for panel in solid_tab_panels(app)}


def let_fusion_take_note():
    """Processes events for a second. Fusion takes note of a changed pin within a fifth of a second."""
    end = time.monotonic() + 1
    while time.monotonic() < end:
        adsk.doEvents()


def panels_remembering_pin(app):
    """The panels on the Solid tab in which Fusion remembers the button as pinned. It shows the button in all of them
    from its next start on. The API reports only the panels that hold it."""
    let_fusion_take_note()
    text = app.executeTextCommand('Options.Get ToolbarCustomizationXMLString')
    toolbars = ElementTree.fromstring(text[text.index('<ToolbarCustomization>'):])
    pins = {panel.get('Id'): panel.get('Value').split(';')
            for panel in toolbars.iterfind('Toolbar[@Id="FusionAssetType"]/Panel')}
    return [panel.id for panel in solid_tab_panels(app) if BUTTON_ID in pins.get(panel.id, [])]


def check_where_the_button_goes(app, folder, expected, case):
    """Checks the panel and that stopping cleans up. Returns the ids of the controls in the panel with the button."""
    before = controls_on_solid_tab(app)
    entry = load_command(folder)
    entry.start()
    pinned = [panel.id for panel in solid_tab_panels(app) if panel.promotedControls.itemById(BUTTON_ID)]
    remembered = panels_remembering_pin(app)
    controls = controls_on_solid_tab(app).get(expected, [])
    entry.stop()
    check(pinned == [expected], '{}, the button is pinned on the Solid tab in {} (expected {})'.format(
        case, pinned, expected))
    check(remembered == [expected], '{}, Fusion remembers the pin in {} (expected {})'.format(
        case, remembered, expected))
    check(controls_on_solid_tab(app) == before, '{}, stopping the add-in leaves the Solid tab as it was'.format(case))
    return controls


@contextlib.contextmanager
def panel_with_another_button(app):
    """The test's own panel, with another pinned button in it. Fusion always keeps one button pinned in a panel, so the
    test button can only be unpinned beside another one."""
    ui = app.userInterface
    definition = ui.commandDefinitions.addButtonDefinition(OWN_PANEL + '_neighbor', 'Neighbor', '')
    tab = ui.workspaces.itemById('FusionSolidEnvironment').toolbarTabs.itemById('SolidTab')
    panel = tab.toolbarPanels.add(OWN_PANEL, 'TEST')
    neighbor = panel.controls.addCommand(definition)
    neighbor.isPromoted = True
    try:
        yield panel
    finally:
        neighbor.isPromoted = False  # It has no icon, so Fusion lets it be and forgets the panel's pins.
        let_fusion_take_note()
        neighbor.deleteMe()
        panel.deleteMe()
        definition.deleteMe()


def check_pin_is_kept(app, folder):
    """Unpins the button as someone does by hand in the toolbar, pins it again, and looks for it after the next start
    each time."""
    with panel_with_another_button(app) as panel:
        for pinned in (False, True, False):
            entry = load_command(folder)
            entry.start()
            panel.controls.itemById(BUTTON_ID).isPromoted = pinned
            entry.stop()
            entry = load_command(folder)
            entry.start()
            remembered = panels_remembering_pin(app)
            placed = panel.controls.itemById(BUTTON_ID) is not None
            entry.stop()
            check(placed and remembered == ([OWN_PANEL] if pinned else []),
                  '{} by hand, the button is in its panel ({}) and pinned in {} after the next start'.format(
                      'pinned' if pinned else 'unpinned', placed, remembered))


def run(context):
    app = adsk.core.Application.get()
    try:
        with tempfile.TemporaryDirectory() as copies:
            own = addin_with_config(os.path.join(copies, 'own'), OWN_PANEL_CONFIG)
            broken = addin_with_config(os.path.join(copies, 'broken'), OWN_PANEL_CONFIG[:-1])
            controls = check_where_the_button_goes(app, ADDIN_DIR, 'SolidModifyPanel', 'as shipped')
            after_move = controls[controls.index('FusionMoveCommand') + 1:]
            check(after_move[:1] == [BUTTON_ID], 'as shipped, the button comes right after Move/Copy (found {})'.format(
                after_move[:1]))
            check_where_the_button_goes(app, broken, 'SolidModifyPanel', 'with a mistake in config.json')
            check_where_the_button_goes(app, own, OWN_PANEL, 'with use_custom_panel on')
            check_pin_is_kept(app, own)
    except Exception:
        check(False, 'test run raised:\n{}'.format(traceback.format_exc()))
    report(app)
