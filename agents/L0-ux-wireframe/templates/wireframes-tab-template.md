TEMPLATE NOTES: rules for the agent, not output. The markup starts at the first # heading.
wireframes-tab-template.md — the markup of ONE feature’s tab in the product prototype wireframes.html (one tab per
feature). Read by L0-ux-wireframe with wireframes-template.md. Every {…} is a fill rule, never text to copy.
  - The agent writes ONLY its feature’s tab: one section element, class wf-tab, id the feature id. It is sent to
    tool-L0-wireframe-tab-merger as tab_html, with tab_label "{feature id} · {feature title}", and the tool puts it in feature-id order. The page head, the
    stylesheets and the tab bar are in the agent instructions (PAGE FRAME), used only by the first feature. The agent
    never writes a style rule into a tab.
  - A tab holds the screens and messages its feature’s journeys define (DRAWN, STUB, MESSAGE, MESSAGE STUB blocks).
    A screen the feature reuses gets a REUSED reference frame (id ref-{feature id}-{SCR-…}) that links to the real
    screen in the defining feature’s tab, and it is never redrawn.
  - Ids are copied from the journeys verbatim and are feature-scoped (SCR-01.4-01), so they are unique across tabs.
    A link to any screen in the file works across tabs: the tab holding the target opens.
  - Product screens use ONLY design-system component markup and classes. No style attribute, no raw colour, no
    script, no event handler, no external request. Icons only as the design system states them.
  - The prototype chrome uses only these classes: wf-tab, wf-tab__grid, wf-rail, wf-stub-link, wf-reused-link,
    wf-tab__body, wf-tab__title, wf-scope, wf-screen, wf-note, wf-states, wf-state, wf-frame, wf-frame--mobile,
    wf-frame--web, wf-frame--console, wf-frame--message, wf-stub, wf-reused, wf-gap.
  - Sample data is fictional. No real names, phone numbers or ids.
  - Every frame carries its annotation strip (wf-note), and every blocked screen gets a stub, never a design.
  - Inside a frame the screen landmarks are header and div, and its title is an h3.
Worked example (style reference only, never a source of facts): ../examples/harvestlink/wireframes.html, two tabs.
END OF TEMPLATE NOTES

# Tab

One per feature. The screen sections go inside wf-tab__body, after the scope: one per screen the feature defines, in
inventory order, using the DRAWN or the STUB block, one per message using the MESSAGE or the MESSAGE STUB block, then
one REUSED block per reused screen or message.

```html
<section class="wf-tab" id="{feature id}" aria-label="{feature id} {feature title}">
  <div class="wf-tab__grid">

    <nav class="wf-rail" aria-label="{feature id} screens">
      <strong>{feature id}</strong>
      <p>{feature title}</p>
      {Repeat per persona of the feature’s journeys (defined or reused):}
      <h2>{P-…} {Persona role}</h2>
        {Repeat per journey of that persona:}
        <h3>{J-…} {Journey title}</h3>
          {Repeat per screen or message the journey reaches, in the order it first reaches it:}
          <a href="#{SCR-… | MSG-… | ref-{feature id}-SCR-…}" class="{wf-stub-link when Stub, wf-reused-link when Reused, else omit the attribute}">{SCR-… | MSG-…} {Name}</a>
    </nav>

    <div class="wf-tab__body">
      <p class="wf-tab__title">{feature id} · {feature title}</p>

      <section class="wf-scope" aria-label="Scope of {feature id}">
        <strong>Scope · {feature id} {feature title}</strong>
        <table>
          <tr><th>Jira key</th><th>Task</th><th>Screens</th><th>Outcome</th></tr>
          {One row per design task of the feature, as in Section 2 of wireframes-{feature id}.md:}
          <tr><td>{Jira key} · {T- id}</td><td>{task title}</td><td>{SCR-/MSG- ids}</td><td>{Drawn | Stubbed | Finding}</td></tr>
        </table>
        <p>{"Related frontend task(s): {keys}." when any. "Reused, drawn in their own feature’s tab: {SCR ids and features}." when any.}</p>
      </section>

      {The screen and message sections, as described above}

    </div>
  </div>
</section>
```

# DRAWN screen

```html
<section class="wf-screen" id="{SCR-…}" aria-labelledby="{SCR-…}-h">
  <h2 id="{SCR-…}-h">{SCR-…} {Screen name}</h2>
  <p class="wf-note">{SCR-…} · {Jira keys, joined by ", "} · Steps {the inventory row’s Used by ids} · {FR ids} · {F- ids} · Release {MVP | Phase n} · {channel}</p>
  <div class="wf-states">
    {Repeat per state in the inventory row, in the order listed:}
    <figure class="wf-state">
      <div class="wf-frame wf-frame--{mobile | web | console, from the screen’s channel}">
        <div class="{design system screen class}">
          <header class="{design system app bar}">
            {Back link to the screen the user came from, when there is one: <a href="#{SCR-…}">Back to {name}</a>}
            <h3 class="{design system app bar title}">{screen title, with fictional sample data}</h3>
          </header>
          <div class="{design system content class}">
            {The screen in this state, built only from design-system component markup.
             The first state: every Data shown field and every Action of the inventory row.
             loading: the design system skeleton pattern, actions shown disabled (aria-disabled set to true).
             empty: the design system empty-state pattern, saying what will appear here.
             error: the field or banner error pattern, with a message saying how to recover.
             success: the success banner and the next action.
             offline, no-permission: the warning banner, then what the user can still do.
             An action leading to another touchpoint: <a href="#{SCR-… | MSG-…}">{verb}</a>, which may be in
             another feature’s tab when that tab exists. A screen of a feature with no tab yet: plain text,
             <span aria-disabled="true" title="Drawn in {feature id}">{verb}</span>.
             A To be set value or behaviour: the design system placeholder, reading To be set (UQ-…): {what}.
             A need the design system does not cover: <div class="wf-gap">DSG-… · {need} — {why no component fits}</div>
             Every input has a label element tied to it, and every icon-only link has an aria-label.}
          </div>
        </div>
      </div>
      <figcaption>{state name}</figcaption>
    </figure>
  </div>
</section>
```

# STUB screen (blocked)

```html
<section class="wf-screen" id="{SCR-…}" aria-labelledby="{SCR-…}-h">
  <h2 id="{SCR-…}-h">{SCR-…} {Screen name}</h2>
  <p class="wf-note">{SCR-…} · {Jira keys} · Steps {ids} · {FR ids} · {F- ids} · Release {release} · STUB</p>
  <div class="wf-frame wf-frame--{channel, else the main frame of the design system} wf-stub">
    <p><strong>{Screen name}</strong></p>
    <p>{Purpose, from the inventory row}</p>
    <p>Blocked by {UQ-…}: {the open question in one clause}</p>
    <p>{Keeps navigation unbroken. For each touchpoint the journeys reach next: Continues to: <a href="#{SCR-…}">{SCR-…} {name}</a>. For the one before: Back to: <a href="#{SCR-…}">{SCR-…} {name}</a>}</p>
  </div>
</section>
```

# MESSAGE

```html
<section class="wf-screen" id="{MSG-…}" aria-labelledby="{MSG-…}-h">
  <h2 id="{MSG-…}-h">{MSG-…} {Message name}</h2>
  <p class="wf-note">{MSG-…} · {channel: push | SMS | email} · Trigger: {trigger} · Steps {ids} · {FR ids} · {Jira keys}</p>
  <div class="wf-frame wf-frame--message">
    {The message as the design system notification, SMS or email pattern, containing every Must include item,
     with fictional sample values. A tap target leading to a screen is <a href="#{SCR-…}">{text}</a>.}
  </div>
</section>
```

# REUSED screen or message (defined and drawn in an earlier feature’s tab)

```html
<section class="wf-screen" id="ref-{feature id}-{SCR-…}" aria-labelledby="ref-{feature id}-{SCR-…}-h">
  <h2 id="ref-{feature id}-{SCR-…}-h">{SCR-…} {Screen name}</h2>
  <p class="wf-note">{SCR-…} · Reused from {defining feature id} · Used here by {this feature’s step and path ids} · REUSED</p>
  <div class="wf-frame wf-frame--{channel} wf-reused">
    <p><strong>{Screen name}</strong></p>
    <p>Defined and drawn in {defining feature id}: <a href="#{SCR-…}">open {SCR-…} {Screen name}</a></p>
    <p>{Keeps navigation unbroken. For each of this feature’s touchpoints the journeys reach next: Continues to: <a href="#{SCR-…}">{SCR-…} {name}</a>}</p>
  </div>
</section>
```

# MESSAGE STUB (channel or content blocked)

```html
<section class="wf-screen" id="{MSG-…}" aria-labelledby="{MSG-…}-h">
  <h2 id="{MSG-…}-h">{MSG-…} {Message name}</h2>
  <p class="wf-note">{MSG-…} · channel To be decided · Trigger: {trigger} · Steps {ids} · {FR ids} · STUB</p>
  <div class="wf-frame wf-frame--message wf-stub">
    <p><strong>{Message name}</strong></p>
    <p>Must include: {the Must include items}</p>
    <p>Blocked by {UQ-…}: {the open question in one clause}</p>
    <p>Back to: <a href="#{SCR-…}">{SCR-…} {name}</a></p>
  </div>
</section>
```
