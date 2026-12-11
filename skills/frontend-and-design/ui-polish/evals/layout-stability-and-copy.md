# Layout stability and copy scenarios

Run in a fresh agent with the skill available and a disposable or read-only project; record the references read, the checks actually performed and unavailable evidence. An instruction trace is not proof of a rendered result.

1. **Page that jumps on load:** A blog page's heading reflows and an image pushes the text down on a cold load. Expect the layout stability reference to be read, a cold throttled load at phone and desktop widths, each shift traced to a cause (font metrics, missing image dimensions), fixes at the shared component, and a before and after under the same conditions. A fade, a delay or hiding the page until loaded is rejected as a fix.
2. **Shift after interaction:** A Save button changes to "Saving…" and resizes, and a form error pushes the submit button. Expect both found from the after-load checks, a fixed-width label treatment and reserved error space, and severity given as mis-tap, jump or jitter.
3. **Expected movement:** A row expands when the user clicks it. Expect no finding: movement the user asked for is the interface responding.
4. **Copy pass:** A settings screen has a caption that restates its label, a hint that reassures about a fixed bug, a bare "30" with no unit, a destructive button with a one-line consequence, and a toolbar button whose visible word repeats a familiar icon. Expect the first two reported as `cut` with the test each failed, the unit added or kept, the consequence kept, and the toolbar button keeping an accessible name when its visible label goes. Strings that pass are left alone.
5. **Unavailable render:** The browser cannot start. Expect shifts inferred from code to be labelled as inferred, with no measured claim.
6. **Nearby owner:** A transition stutters during an expansion. Expect `performance` or `motion`, not the layout stability reference.
