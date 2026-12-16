"use strict";

const rail = document.querySelector(".filter-rail");
const controls = document.querySelector(".search-controls");
const search = document.querySelector("#lecture-search");
const counter = document.querySelector("#lecture-count");
const topicButtons = Array.from(rail.querySelectorAll("button[data-select-topic]"));
const lectures = Array.from(document.querySelectorAll(".lecture")).map(element => ({
  element,
  topic: element.dataset.topic,
  text: element.textContent.toLowerCase().replace(/\s+/g, " ").trim(),
}));

const incoming = new URLSearchParams(window.location.search).get("topic");
let topic = topicButtons.some(button => button.dataset.selectTopic === incoming) ? incoming : "all";

function updateLectures() {
  const terms = search.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
  let matches = 0;
  for (const { element, text, topic: lectureTopic } of lectures) {
    const visible = (topic === "all" || topic === lectureTopic) && terms.every(term => text.includes(term));
    element.hidden = !visible;
    if (visible) matches++;
  }
  for (const button of topicButtons) {
    button.setAttribute("aria-pressed", String(button.dataset.selectTopic === topic));
  }
  counter.textContent = matches
    ? `${matches} of ${lectures.length} lectures shown.`
    : "No lectures match. Try another term or choose All lectures.";
}

for (const button of topicButtons) {
  button.addEventListener("click", () => {
    topic = button.dataset.selectTopic;
    updateLectures();
  });
}
search.addEventListener("input", updateLectures);
rail.hidden = false;
controls.hidden = false;
updateLectures();
