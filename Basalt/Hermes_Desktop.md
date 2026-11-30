# Using Original Inkling with Hermes Desktop

The existing `ai-research` profile is configured with model `inkling-2-mini-sq-20`, provider `lmstudio`, and endpoint `http://127.0.0.1:8080/v1`. The provider label is Hermes's existing OpenAI-compatible route; Basalt serves the API. The profile's model alias matches the tested Basalt profile.

1. Open a new PowerShell 7 window and run `basalt start inkling`. Leave this window open. The equivalent full command is:

   ```powershell
   & 'E:\Softwares\Basalt\basalt-v0.6.0-windows-x64\bin\basalt.exe' serve --config 'E:\Softwares\Basalt\inkling-original-hermes-64k.json'
   ```

2. Wait for the server to report that it is ready on `127.0.0.1:8080`.
3. In Hermes Desktop, choose the local gateway and the **ai-research** profile in the Sessions sidebar profile rail. If the rail is hidden, use the **Profiles** dropdown in the status bar. Start a new chat.
4. Check the model in the composer picker next to the microphone. The existing profile is configured for `inkling-2-mini-sq-20`; the picker can retain a prior choice, so select the configured model if necessary. Send a short test message.
5. For the profile default, open **Settings → Model → Main model**, check **Applies to** is `ai-research`, and confirm the existing route and model. Click **Apply** if you change them. Do not change your other profiles.

If the route is missing, **Settings → Providers → Custom Endpoints** can configure an OpenAI Chat Completions endpoint at `http://127.0.0.1:8080/v1` for the intended profile. Use the model ID shown by that server, save and test it, then select it under **Settings → Model**. Exact fields can vary by Desktop version.

A server must be running for each Basalt model. The model's `alias` in its Basalt profile must match the model ID selected in Hermes. The Qwen Basalt model has not yet been installed or tested here; its profile and Hermes route still need to be set up. The 64K setting is a configured context limit, not a demonstrated reliable maximum.
