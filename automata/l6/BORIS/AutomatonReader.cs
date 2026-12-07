using System;
using System.Collections.Generic;
using System.IO;

namespace Boris;

public static class AutomatonReader
{
    public static Automaton Read(TextReader reader)
    {
        Automaton automaton = new Automaton();

        string line = reader.ReadLine();
        string[] firstTokens = line == null ? new string[0] : SplitTokens(line);
        if (firstTokens.Length == 0 || !int.TryParse(firstTokens[0], out int stateCount) || stateCount <= 0)
        {
            throw new InvalidOperationException("The first line must contain a positive number of states.");
        }
        automaton.StateCount = stateCount;

        line = reader.ReadLine();
        if (line == null)
        {
            throw new InvalidOperationException("The second line must list accepting states.");
        }

        string[] finalTokens = SplitTokens(line);
        foreach (string token in finalTokens)
        {
            if (!int.TryParse(token, out int state))
            {
                throw new InvalidOperationException("Accepting states must be integers.");
            }
            if (state < 0 || state >= automaton.StateCount)
            {
                throw new InvalidOperationException("An accepting state is outside the range 0..n-1.");
            }
            automaton.Finals.Add(state);
        }

        string transitionLine;
        while ((transitionLine = reader.ReadLine()) != null)
        {
            if (string.IsNullOrWhiteSpace(transitionLine))
            {
                continue;
            }
            string[] tokens = SplitTokens(transitionLine);
            if (tokens.Length != 3 || !int.TryParse(tokens[0], out int from) || !int.TryParse(tokens[1], out int to))
            {
                throw new InvalidOperationException("Each transition must have exactly three fields: from to symbol.");
            }
            string symbol = tokens[2];
            if (from < 0 || from >= automaton.StateCount || to < 0 || to >= automaton.StateCount)
            {
                throw new InvalidOperationException("A transition state is outside the range 0..n-1.");
            }
            if (symbol == "-")
            {
                throw new InvalidOperationException("The symbol '-' is reserved for missing transitions.");
            }
            automaton.Alphabet.Add(symbol);
            automaton.Transitions.Add(new Transition { From = from, To = to, Symbol = symbol });
        }

        return automaton;
    }

    private static string[] SplitTokens(string line)
    {
        return line.Split(new[] { ' ', '\t', '\r', '\n' }, StringSplitOptions.RemoveEmptyEntries);
    }
}
