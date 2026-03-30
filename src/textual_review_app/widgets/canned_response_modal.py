from textual.app import ComposeResult
from textual.containers import Vertical, Horizontal
from textual.screen import ModalScreen
from textual.widgets import Button, Label, Input, ListItem, ListView


class CannedResponseModal(ModalScreen[str | None]):
    BINDINGS = [
        ('escape', 'dismiss', 'Close'),
        ('enter', 'select_highlighted', 'Select'),
    ]

    def __init__(self, responses: list[str]):
        super().__init__()
        self.responses = responses

    def compose(self) -> ComposeResult:
        with Vertical(id='modal-container'):
            yield Label('Select a canned response or add a new one:')
            self.list_view = ListView(
                *[ListItem(Label(r)) for r in self.responses],
                id='response-list'
            )
            yield self.list_view
            yield Label('Add new canned response:')
            self.new_response_input = Input(placeholder='Type new response here...', id='new-response')
            yield self.new_response_input
            with Horizontal():
                yield Button('Add & Select', id='add', variant='primary')
                yield Button('Select', id='ok', variant='success')
                yield Button('Cancel', id='cancel', variant='error')

    def on_mount(self) -> None:
        if self.responses:
            self.list_view.index = 0
        self.list_view.focus()
        self.log(f'CannedResponseModal mounted with {len(self.responses)} responses')

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == 'ok':
            self._select_current()
        elif event.button.id == 'add':
            if self.new_response_input.value:
                self.dismiss(f'ADD:{self.new_response_input.value}')
            else:
                self._select_current()
        elif event.button.id == 'cancel':
            self.dismiss(None)

    def on_list_view_selected(self, event: ListView.Selected) -> None:
        self.dismiss(str(event.item.query_one(Label).renderable))

    def _select_current(self) -> None:
        selected = self.list_view.highlighted_child
        if selected:
            # The label is the first child of ListItem
            label = selected.query_one(Label)
            self.dismiss(str(label.renderable))
        elif self.responses:
            # if nothing is highlighted but there are responses, use the first one
            self.dismiss(self.responses[0])
        else:
            self.dismiss(None)

    def on_key(self, event) -> None:
        if event.key == 'enter':
            if self.new_response_input.has_focus:
                if self.new_response_input.value:
                    self.dismiss(f'ADD:{self.new_response_input.value}')
                else:
                    self._select_current()
            else:
                self._select_current()
            event.prevent_default()
            event.stop()
        elif event.key == 'escape':
            self.dismiss(None)
            event.prevent_default()
            event.stop()

    def action_select_highlighted(self) -> None:
        if self.new_response_input.has_focus and self.new_response_input.value:
            self.dismiss(f'ADD:{self.new_response_input.value}')
        else:
            self._select_current()

    def action_dismiss(self):
        self.dismiss(None)
