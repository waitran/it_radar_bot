from tests.personal_support import PersonalCase


class MenuTests(PersonalCase):
    def reply(self):
        return self.db.pending_reply(10**12)

    def test_menu_does_not_subscribe_and_cancels_input(self):
        self.db.user_control(101, active=False)
        self.callback('input:101:city')
        self.command('/menu')
        self.assertFalse(self.db.user(101)['is_active'])
        self.assertEqual(self.db.get_flag('preference_input:101'), '')
        self.assertIn('menu:101:settings', str(self.reply()['reply_markup']))

    def test_navigation_and_subscription(self):
        for section in ('settings', 'saved', 'week', 'reminders', 'status', 'help'):
            self.callback('menu:101:' + section)
            self.assertIn('menu:101:menu', str(self.reply()['reply_markup']))
        self.callback('menu:101:stop')
        self.assertFalse(self.db.user(101)['is_active'])
        self.callback('menu:101:start')
        self.assertTrue(self.db.user(101)['is_active'])

    def test_forged_buttons(self):
        self.callback('menu:202:stop')
        self.assertTrue(self.db.user(202)['is_active'])
        self.callback('menu:101:stop', chat=202)
        self.assertTrue(self.db.user(101)['is_active'])
        self.callback('menu:101:check')
        self.assertFalse(self.bot.scan_requested.is_set())

    def test_owner_button_and_action(self):
        self.cfg.owner_id=101
        self.command('/menu')
        self.assertIn('menu:101:check', str(self.reply()['reply_markup']))
        self.command('/menu', uid=202)
        row=self.db._conn.execute('SELECT reply_markup FROM command_replies WHERE telegram_id=202').fetchone()
        self.assertNotIn(':check', row['reply_markup'])
        self.callback('menu:101:check')
        self.assertTrue(self.bot.scan_requested.is_set())

    def test_replayed_menu_update_does_not_change_subscription(self):
        from app.main import handle_update
        self.callback('menu:101:start')
        old_id = self.counter
        self.callback('menu:101:stop')
        handle_update(self.bot, {'update_id': old_id, 'callback_query': {
            'id': 'replayed', 'from': {'id': 101},
            'message': {'chat': {'id': 101, 'type': 'private'}},
            'data': 'menu:101:start'}})
        self.assertFalse(self.db.user(101)['is_active'])
