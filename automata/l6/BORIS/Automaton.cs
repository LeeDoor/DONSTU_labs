using System;
using System.Collections.Generic;
using System.IO;

namespace Boris;

public struct Transition
{
    public int From { get; set; }
    public int To { get; set; }
    public string Symbol { get; set; }
}

public class Automaton
{
    public int StateCount { get; set; }
    public int Start { get; set; }
    public SortedSet<int> Finals { get; set; } = new SortedSet<int>();
    public SortedSet<string> Alphabet { get; set; } = new SortedSet<string>();
    public List<Transition> Transitions { get; set; } = new List<Transition>();

    public void Print(TextWriter outStream)
    {
        outStream.Write(StateCount);
        outStream.Write('\n');
        bool first = true;
        foreach (int state in Finals)
        {
            if (!first)
            {
                outStream.Write(' ');
            }
            outStream.Write(state);
            first = false;
        }
        outStream.Write('\n');
        foreach (Transition transition in Transitions)
        {
            outStream.Write(transition.From);
            outStream.Write(' ');
            outStream.Write(transition.To);
            outStream.Write(' ');
            outStream.Write(transition.Symbol);
            outStream.Write('\n');
        }
    }

    public Automaton Minimize()
    {
        Validate();
        MinimizationContext context = CreateContext();
        BuildTransitionTable(context);
        FindReachableStates(context);
        InitializePartition(context);
        RefinePartitions(context);
        PrintPartitionHistory(context);
        BuildBlocks(context);
        NumberBlocks(context);
        return BuildMinimizedAutomaton(context);
    }

    private void Validate()
    {
        if (StateCount <= 0 || Start < 0 || Start >= StateCount)
        {
            throw new InvalidOperationException("Invalid automaton state count or start state.");
        }
        foreach (int state in Finals)
        {
            if (state < 0 || state >= StateCount)
            {
                throw new InvalidOperationException("A final state is outside the automaton.");
            }
        }
    }

    private MinimizationContext CreateContext()
    {
        MinimizationContext context = new MinimizationContext();
        context.Sink = StateCount;
        context.TotalStates = StateCount + 1;
        context.OmitSink = false;
        context.Alphabet = new SortedSet<string>(Alphabet);
        context.TransitionTable = new List<Dictionary<string, int>>(StateCount);
        for (int i = 0; i < StateCount; i++)
        {
            context.TransitionTable.Add(new Dictionary<string, int>());
        }
        context.States = new List<int>();
        context.BlockOf = new List<int>(context.TotalStates);
        for (int i = 0; i < context.TotalStates; i++)
        {
            context.BlockOf.Add(-1);
        }
        context.Equivalences = new List<List<int>>();
        context.Blocks = new List<List<int>>();
        context.Number = new List<int>();
        context.Order = new List<int>();
        return context;
    }

    private void BuildTransitionTable(MinimizationContext context)
    {
        context.TransitionTable = new List<Dictionary<string, int>>(StateCount);
        for (int i = 0; i < StateCount; i++)
        {
            context.TransitionTable.Add(new Dictionary<string, int>());
        }

        foreach (Transition transition in Transitions)
        {
            if (transition.From < 0 || transition.From >= StateCount ||
                transition.To < 0 || transition.To >= StateCount)
            {
                throw new InvalidOperationException("A transition state is outside the range 0..n-1.");
            }
            if (context.TransitionTable[transition.From].ContainsKey(transition.Symbol))
            {
                throw new InvalidOperationException("The automaton is not deterministic.");
            }
            context.TransitionTable[transition.From][transition.Symbol] = transition.To;
            context.Alphabet.Add(transition.Symbol);
        }
    }

    private int NextState(MinimizationContext context, int state, string symbol)
    {
        if (state == context.Sink)
        {
            return context.Sink;
        }
        Dictionary<string, int> transitionTable = context.TransitionTable[state];
        if (!transitionTable.TryGetValue(symbol, out int target))
        {
            return context.Sink;
        }
        return target;
    }

    private void FindReachableStates(MinimizationContext context)
    {
        bool[] reachable = new bool[context.TotalStates];
        Queue<int> queue = new Queue<int>();
        reachable[Start] = true;
        queue.Enqueue(Start);
        while (queue.Count > 0)
        {
            int state = queue.Dequeue();
            foreach (string symbol in context.Alphabet)
            {
                int target = NextState(context, state, symbol);
                if (!reachable[target])
                {
                    reachable[target] = true;
                    queue.Enqueue(target);
                }
            }
        }
        context.States = new List<int>();
        for (int state = 0; state < context.TotalStates; state++)
        {
            if (reachable[state])
            {
                context.States.Add(state);
            }
        }
    }

    private void InitializePartition(MinimizationContext context)
    {
        Dictionary<bool, int> blockIds = new Dictionary<bool, int>();
        foreach (int state in context.States)
        {
            bool accepting = state != context.Sink && Finals.Contains(state);
            if (!blockIds.TryGetValue(accepting, out int id))
            {
                id = blockIds.Count;
                blockIds.Add(accepting, id);
            }
            context.BlockOf[state] = id;
        }
        context.Equivalences.Add(new List<int>(context.BlockOf));
    }

    private bool SamePartition(List<int> first, List<int> second, List<int> states)
    {
        for (int i = 0; i < states.Count; i++)
        {
            for (int j = i + 1; j < states.Count; j++)
            {
                if ((first[states[i]] == first[states[j]]) != (second[states[i]] == second[states[j]]))
                {
                    return false;
                }
            }
        }
        return true;
    }

    private void RefinePartitions(MinimizationContext context)
    {
        while (true)
        {
            Dictionary<string, int> blockIds = new Dictionary<string, int>();
            List<int> refined = new List<int>(context.TotalStates);
            for (int i = 0; i < context.TotalStates; i++)
            {
                refined.Add(-1);
            }

            foreach (int state in context.States)
            {
                string key = context.BlockOf[state].ToString();
                foreach (string symbol in context.Alphabet)
                {
                    key = key + " " + context.BlockOf[NextState(context, state, symbol)];
                }
                if (!blockIds.TryGetValue(key, out int id))
                {
                    id = blockIds.Count;
                    blockIds.Add(key, id);
                }
                refined[state] = id;
            }

            context.Equivalences.Add(new List<int>(refined));
            bool stable = SamePartition(context.BlockOf, refined, context.States);
            context.BlockOf = refined;
            if (stable)
            {
                return;
            }
        }
    }

    private void PrintState(MinimizationContext context, int state)
    {
        bool accepting = state != context.Sink && Finals.Contains(state);
        string color = accepting ? "\033[31m" : "\033[0m";
        if (!accepting && state == Start)
        {
            color = "\033[32m";
        }
        Console.Out.Write(color);
        if (state == context.Sink)
        {
            Console.Out.Write("sink");
        }
        else
        {
            Console.Out.Write('q');
            Console.Out.Write(state);
        }
        Console.Out.Write("\033[0m");
    }

    private void PrintPartition(MinimizationContext context, int order)
    {
        SortedDictionary<int, List<int>> blocks = new SortedDictionary<int, List<int>>();
        foreach (int state in context.States)
        {
            int blockId = context.Equivalences[order][state];
            if (!blocks.ContainsKey(blockId))
            {
                blocks.Add(blockId, new List<int>());
            }
            blocks[blockId].Add(state);
        }
        Console.Out.Write(order);
        Console.Out.Write("-эвивалентность: ");
        bool firstBlock = true;
        foreach (KeyValuePair<int, List<int>> block in blocks)
        {
            if (!firstBlock)
            {
                Console.Out.Write(' ');
            }
            Console.Out.Write('{');
            List<int> blockStates = block.Value;
            for (int i = 0; i < blockStates.Count; i++)
            {
                if (i > 0)
                {
                    Console.Out.Write(", ");
                }
                PrintState(context, blockStates[i]);
            }
            Console.Out.Write('}');
            firstBlock = false;
        }
        Console.Out.Write('\n');
    }

    private void PrintPartitionHistory(MinimizationContext context)
    {
        for (int i = 0; i < context.Equivalences.Count; i++)
        {
            PrintPartition(context, i);
        }
        int last = context.Equivalences.Count - 1;
        bool equal = SamePartition(context.Equivalences[last - 1], context.Equivalences[last], context.States);
        Console.Out.Write("E_");
        Console.Out.Write(last - 1);
        Console.Out.Write(" = E_");
        Console.Out.Write(last);
        Console.Out.Write(": ");
        Console.Out.Write(equal ? "да" : "нет");
        Console.Out.Write('\n');
    }

    private void BuildBlocks(MinimizationContext context)
    {
        int blockCount = 0;
        foreach (int state in context.States)
        {
            blockCount = Math.Max(blockCount, context.BlockOf[state] + 1);
        }
        context.Blocks = new List<List<int>>();
        for (int i = 0; i < blockCount; i++)
        {
            context.Blocks.Add(new List<int>());
        }
        foreach (int state in context.States)
        {
            context.Blocks[context.BlockOf[state]].Add(state);
        }
    }

    private void NumberBlocks(MinimizationContext context)
    {
        int startBlock = context.BlockOf[Start];
        int sinkBlock = context.BlockOf[context.Sink];
        context.OmitSink = sinkBlock >= 0 && sinkBlock != startBlock;
        context.Number = new List<int>(context.Blocks.Count);
        for (int i = 0; i < context.Blocks.Count; i++)
        {
            context.Number.Add(-1);
        }
        context.Order = new List<int>();
        context.Order.Add(startBlock);
        context.Number[startBlock] = 0;
        Queue<int> queue = new Queue<int>();
        queue.Enqueue(startBlock);
        while (queue.Count > 0)
        {
            int block = queue.Dequeue();
            int representative = context.Blocks[block][0];
            foreach (string symbol in context.Alphabet)
            {
                int target = context.BlockOf[NextState(context, representative, symbol)];
                if (context.OmitSink && target == sinkBlock)
                {
                    continue;
                }
                if (context.Number[target] != -1)
                {
                    continue;
                }
                context.Number[target] = context.Order.Count;
                context.Order.Add(target);
                queue.Enqueue(target);
            }
        }
    }

    private Automaton BuildMinimizedAutomaton(MinimizationContext context)
    {
        Automaton result = new Automaton();
        result.StateCount = context.Order.Count;
        result.Alphabet = new SortedSet<string>(context.Alphabet);
        int sinkBlock = context.BlockOf[context.Sink];
        for (int i = 0; i < context.Order.Count; i++)
        {
            int block = context.Order[i];
            int representative = context.Blocks[block][0];
            foreach (int state in context.Blocks[block])
            {
                if (state != context.Sink && Finals.Contains(state))
                {
                    result.Finals.Add(i);
                    break;
                }
            }
            foreach (string symbol in context.Alphabet)
            {
                int target = context.BlockOf[NextState(context, representative, symbol)];
                if (context.OmitSink && target == sinkBlock)
                {
                    continue;
                }
                result.Transitions.Add(new Transition { From = i, To = context.Number[target], Symbol = symbol });
            }
        }
        return result;
    }

    private class MinimizationContext
    {
        public int Sink { get; set; }
        public int TotalStates { get; set; }
        public bool OmitSink { get; set; }
        public SortedSet<string> Alphabet { get; set; }
        public List<Dictionary<string, int>> TransitionTable { get; set; }
        public List<int> States { get; set; }
        public List<int> BlockOf { get; set; }
        public List<List<int>> Equivalences { get; set; }
        public List<List<int>> Blocks { get; set; }
        public List<int> Number { get; set; }
        public List<int> Order { get; set; }
    }
}
