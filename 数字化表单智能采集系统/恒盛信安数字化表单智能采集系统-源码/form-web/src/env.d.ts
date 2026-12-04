/// <reference types="vite/client" />

// 这文件是给 TypeScript 补类型用的，没啥运行时代码
// 当时 sortablejs 没带类型，拖拽那块一直报红，干脆自己在这儿声明一下

declare module '*.vue' {
  import type { DefineComponent } from 'vue'
  // .vue 文件导入进来就是个组件，统一按这个类型认
  const zuJian: DefineComponent<{}, {}, any>
  export default zuJian
}

declare module 'sortablejs' {
  // 拖拽结束那会儿拿到的东西，从哪拖来、拖到哪、原来第几个、现在第几个
  export interface SortableEvent {
    from: HTMLElement
    to: HTMLElement
    oldIndex?: number
    newIndex?: number
  }

  // 初始化拖拽时要传的配置，用了哪几个就写哪几个
  // group 那个既能传字符串也能传对象，看要不要跨列表拖
  export interface SortableOptions {
    group?: string | { name: string; pull?: boolean | string; put?: boolean | string }
    draggable?: string
    handle?: string
    animation?: number
    ghostClass?: string
    onEnd?: (evt: SortableEvent) => void
  }

  export default class Sortable {
    static create(el: HTMLElement, options: SortableOptions): Sortable
    destroy(): void
  }
}
