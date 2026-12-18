// 필터 버튼: 누른 분류의 카드만 보이고, 아래 건수도 바뀐다.

const buttons = document.querySelectorAll(".filters button");
const cards = document.querySelectorAll("#notice-list .card");
const count = document.querySelector("#count");

function showCategory(cat) {
  let shown = 0;

  // 1. 분류가 다른 카드에는 hidden 을 붙이고, 같은 카드는 뗀다
  cards.forEach((card) => {
    const match = cat === "전체" || card.dataset.cat === cat;
    card.classList.toggle("hidden", !match);
    if (match) shown += 1;
  });

  // 2. 누른 버튼에만 active 를 붙인다
  buttons.forEach((button) => {
    button.classList.toggle("active", button.dataset.cat === cat);
  });

  // 3. 건수 문구를 바꾼다
  count.textContent = cat === "전체" ? `공지 ${shown}건` : `${cat} 공지 ${shown}건`;
}

buttons.forEach((button) => {
  button.addEventListener("click", () => showCategory(button.dataset.cat));
});

// 처음 열었을 때는 '전체'를 보여 준다 (건수도 카드 수를 세어서 표시)
showCategory("전체");
